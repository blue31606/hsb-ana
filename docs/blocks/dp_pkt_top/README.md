# `dp_pkt_top`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv)（1688 行）。上層：[`HOLOLINK_top`](../README.md)（`u_dp_pkt_top`）。行為說明見 [dp_pkt_top](../../modules/dp_pkt_top.md)。

Data Plane 封包器。上半是全系統共用的一份：`axis_sif_arb`（rrarb）選出 VP，header FSM 讀設定 RAM 與狀態 / CRC / Eth 三個 RAM 算出 header 向量，交給**唯一一個** `hdr_formation`（dp_pkt_hdr）轉成 AXIS；FSM 在 HDR_WAIT 等它不忙才回 IDLE，所以各 host 埠的 header 是輪流產生的。下半是每個 host 埠一份：`dp_data_inst`（dp_pkt）搬 payload 與算 frame CRC、`gen_hdr_mux` 把 header 與 payload 拼成一個封包、`u_roce_icrc` 附加 ICRC（CoE 直通）。狀態、CRC、Eth RAM 是本模組內的分散式 RAM 陣列，不是 instance。

[![dp_pkt_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節：header FSM 怎麼轉、每個狀態做什麼

一個 FSM 服務所有 VP 與 host 埠。IDLE 時 rrarb 選出 VP；LOAD_STS 到 CALC 逐拍讀這個 VP 的設定 word 並算出位址與 header 欄位；到 `fsm_cnt_target` 時做 commit 握手，同時啟動 `dp_pkt`（payload）與 `dp_pkt_hdr`（header）；STORE 回寫狀態 RAM；HDR_WAIT 等共用的 header 產生器空下來。中間封包只讀 7 個 word，而且 commit 可以等上一包快送完時才發生，所以 header 計算與上一包的傳送重疊（見 [performance §3](../../performance.md#3-hsb-內部的封包間隔逐拍模型)）。紅色是 preempt：有 frame 結束待送時放棄資料封包的計算，讓 metadata 先送。

[![header FSM 怎麼轉、每個狀態做什麼](dp_pkt_fsm.svg)](dp_pkt_fsm.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節：header 怎麼組裝

FSM 讀設定、狀態、Eth RAM 與位址計算的結果，組成 RoCE（70 B）、CoE（46 B）、ImmDt 與 metadata 四種向量，位元組反轉後交給唯一一個 `hdr_formation` 依 header 類型逐拍送出；每個 host 埠的 `gen_hdr_mux` 再把 header 與 `dp_pkt` 的 payload 接成一個封包，經 `roce_icrc` 送往 `eth_pkt`。

[![header 怎麼組裝](dp_pkt_header.svg)](dp_pkt_header.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` | for `gen_host_rx_axis`（i<N_HOST） | [L125](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L125-L131) | [s_apb_reg](../lib/s_apb_reg.md) |
| `dp_data_inst` | `dp_pkt` | for `gen_host_rx_axis`（i<N_HOST） | [L154](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L154-L159) | [dp_pkt](dp_pkt.md) |
| `u_dp_pkt_ts` | `dp_pkt_ts` |  | [L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L206-L208) | [dp_pkt_ts](dp_pkt_ts.md) |
| `u_config_ram` | `s_apb_ram` |  | [L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L249-L253) | [s_apb_ram](../lib/s_apb_ram.md) |
| `axis_sif_arb` | `rrarb` |  | [L711](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L711-L713) |  |
| `hdr_formation` | `dp_pkt_hdr` |  | [L1402](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1402-L1411) | [dp_pkt_hdr](dp_pkt_hdr.md) |
| `u_axis_reg` | `axis_reg` | for `gen_roce_icrc`（n<N_HOST）；if（N_INPT > 16） | [L1526](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1526-L1528) |  |
| `u_roce_icrc` | `roce_icrc` | for `gen_roce_icrc`（n<N_HOST） | [L1549](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1549-L1552) | [roce_icrc](../lib/roce_icrc.md) |
| `assert_dp_pkt_input_axis` | `axis_checker` | `ifdef ASSERT_ON`；for `gen_axis_inp_check`（gi < N_INPT）；assertion，不畫 | [L1598](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1598-L1610) |  |
| `assert_dp_pkt_output_axis` | `axis_checker` | `ifdef ASSERT_ON`；for `gen_axis_out_check`（go < N_HOST）；assertion，不畫 | [L1659](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1659-L1671) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_config_ram` | `header FSM（roce_state）` | cfg_ram_data, cfg_ram_rd_valid | `cfg_ram_data`、`cfg_ram_rd_valid` |
| `u_axis_reg` | `u_roce_icrc` | axis +1 | `crc_en`、`dreg_axis_tdata`、`dreg_axis_tkeep`、`dreg_axis_tlast`、`dreg_axis_tuser`、`dreg_axis_tvalid` |
| `dp_data_inst` | `header FSM（roce_state）` | axis +6 | `crc_idx`、`crc_out`、`crc_valid`、`hif_not_busy_soon`、`sif_tlast`、`unsync`、`unsync_cnt` |
| `dp_data_inst` | `header + payload 拼接` | axis | `dp_axis_tdata`、`dp_axis_tkeep`、`dp_axis_tlast`、`dp_axis_tvalid` |
| `u_reg_map` | `header FSM（roce_state）` | ctrl_reg | `ctrl_reg` |
| `hdr_formation` | `header + payload 拼接` | axis | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid` |
| `hdr_formation` | `header FSM（roce_state）` | hdr_is_busy | `hdr_is_busy` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `APB（輸入）` | `u_config_ram` | APB | `i_apb_m2s_cfg` |
| `i_axis_*（輸入）` | `dp_data_inst` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `其他（輸入）` | `u_dp_pkt_ts` | i_cur_ptp, i_sof | `i_cur_ptp`、`i_sof` |
| `其他（輸入）` | `hdr_formation` | hdr_coe_be, hdr_roce_be | `hdr_coe_be`、`hdr_roce_be` |
| `u_roce_icrc` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `axis_sif_arb` | `header FSM（roce_state）` | sif_gnt, sif_gnt_idx_arb | `sif_gnt`、`sif_gnt_idx_arb` |
| `u_dp_pkt_ts` | `header FSM（roce_state）` | sof_ptp | `sof_ptp` |
| `header FSM（roce_state）` | `axis_sif_arb` | arb_idle, sif_req | `arb_idle`、`sif_req` |
| `header FSM（roce_state）` | `u_config_ram` | 4 條訊號 | `cfg_ram_rd_en`、`cfg_ram_wr_en`、`cfg_ram_wrdata`、`w_cfg_ram_addr` |
| `header FSM（roce_state）` | `dp_data_inst` | axis +4 | `crc_in`、`cur_pkt_len`、`pkt_len_en`、`sif_gnt_idx_r`、`sif_tlast_done` |
| `header + payload 拼接` | `u_axis_reg` | axis | `dout_axis_tdata`、`dout_axis_tkeep`、`dout_axis_tlast`、`dout_axis_tuser`、`dout_axis_tvalid`、`hif_is_1722b` |
| `header FSM（roce_state）` | `hdr_formation` | axis +4 | `hdr_trigger`、`hif_tuser`、`w_hdr_type`、`wr_imm_be`、`wr_imm_pkt_be` |
| `header FSM（roce_state）` | `u_dp_pkt_ts` | ram_rd, sif_gnt_idx_r | `ram_rd`、`sif_gnt_idx_r` |
| `header FSM（roce_state）` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_axis_reg` | `hdr_formation` | hdr_axis_tready | `hdr_axis_tready` |
| `u_roce_icrc` | `hdr_formation` | hdr_axis_tready | `hdr_axis_tready` |

</details>

## 本目錄的其他頁面

- [`dp_pkt`](dp_pkt.md)
- [`dp_pkt_ts`](dp_pkt_ts.md)
- [`dp_pkt_hdr`](dp_pkt_hdr.md)
