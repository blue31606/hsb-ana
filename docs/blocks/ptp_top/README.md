# `ptp_top`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv)（516 行）。上層：[`HOLOLINK_top`](../README.md)（`u_ptp_top`）。行為說明見 [ptp](../../modules/ptp.md)。

[![ptp_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L196-L202) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_tx_vld_pulse_sync` | `pulse_sync` |  | [L277](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L277) | [pulse_sync](../lib/pulse_sync.md) |
| `u_ptp_ingress` | `ptp_ingress` |  | [L291](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L291-L297) | [ptp_ingress](ptp_ingress.md) |
| `u_ptp_parser` | `ptp_parser` |  | [L316](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L316-L318) |  |
| `u_ptp_timer` | `ptp_timer` |  | [L345](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L345-L351) |  |
| `u_ptp_sync` | `ptp_sync` |  | [L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L370) |  |
| `u_ptp_dly` | `ptp_dly` |  | [L394](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L394-L397) | [ptp_dly](ptp_dly.md) |
| `u_ptp_calc` | `ptp_calc` |  | [L439](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L439-L442) | [ptp_calc](ptp_calc.md) |
| `u_dpll` | `dpll` |  | [L470](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L470-L472) |  |
| `u_ptp_egress` | `ptp_egress` |  | [L489](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L489-L495) | [ptp_egress](ptp_egress.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_ptp_parser` | `u_ptp_sync` | axis +7 | `cf_ns`、`flag`、`follow_up_msg_vld`、`seq_id`、`src_clkid`、`src_portid`、`sync_msg_vld`、`timestamp` |
| `u_ptp_parser` | `u_ptp_dly` | axis +10 | `cf_ns`、`dly_resp_msg_vld`、`pdly_req_msg_vld`、`pdly_resp_follow_up_msg_vld`、`pdly_resp_msg_vld`、`req_src_portid`、`req_src_portidentity`、`seq_id` …（共 12） |
| `u_reg_map` | `u_ptp_calc` | 4 條訊號 | `avg_fact`、`dly_asymm`、`is_1588_p2p`、`is_gPTP` |
| `u_reg_map` | `u_dpll` | 5 條訊號 | `dpll_cfg1`、`dpll_cfg1_en`、`dpll_cfg2`、`dpll_cfg2_en`、`dpll_en` |
| `u_reg_map` | `u_ptp_dly` | 4 條訊號 | `is_1588_e2e`、`is_1588_p2p`、`is_gPTP`、`ptp_domain` |
| `u_reg_map` | `u_ptp_parser` | is_gPTP, ptp_domain | `is_gPTP`、`ptp_domain` |
| `u_ptp_dly` | `u_ptp_calc` | 7 條訊號 | `dly_cf_ns`、`dly_follow_up_cf_ns`、`dly_ld`、`dly_t1_ts`、`dly_t2_ts`、`dly_t3_ts`、`dly_t4_ts` |
| `u_ptp_dly` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_sync` | `u_ptp_dly` | dly_req | `dly_req` |
| `u_dpll` | `u_ptp_timer` | fa_adj, fa_adj_vld | `fa_adj`、`fa_adj_vld` |
| `u_dpll` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_sync` | `u_ptp_calc` | 5 條訊號 | `follow_up_cf_ns`、`sync_cf_ns`、`sync_ld`、`sync_t1_ts`、`sync_t2_ts` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_ptp_ingress` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `其他（輸入）` | `u_ptp_dly` | i_dev_mac_addr | `i_dev_mac_addr` |
| `其他（輸入）` | `u_ptp_timer` | i_enable | `i_enable` |
| `其他（輸入）` | `u_tx_vld_pulse_sync` | i_ptp_tx_ts_vld | `i_ptp_tx_ts_vld` |
| `u_ptp_timer` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_timer` | `u_ptp_calc` | ip_dly_asymm | `ip_dly_asymm` |
| `u_ptp_calc` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_calc` | `本層邏輯` | mean_dly_vld | `mean_dly_vld` |
| `u_ptp_timer` | `u_ptp_sync` | nano_sec, sec | `nano_sec`、`sec` |
| `u_ptp_timer` | `u_ptp_dly` | 3 條訊號 | `nano_sec`、`pps`、`sec` |
| `u_ptp_timer` | `其他（輸出）` | 4 條訊號 | `o_frac_nano_sec`、`o_nano_sec`、`o_pps`、`o_sec` |
| `u_ptp_egress` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_ptp_calc` | `u_dpll` | ofm, ofm_vld | `ofm`、`ofm_vld` |
| `u_ptp_ingress` | `u_ptp_parser` | axis +2 | `ptp_rx_axis_tuser`、`ptp_rx_data`、`ptp_rx_vld` |
| `u_ptp_dly` | `u_ptp_egress` | 3 條訊號 | `ptp_tx_data`、`ptp_tx_len`、`ptp_tx_vld` |
| `u_ptp_sync` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_sync` | `u_ptp_timer` | sync_ld, sync_t1_ts | `sync_ld`、`sync_t1_ts` |
| `u_tx_vld_pulse_sync` | `u_ptp_dly` | tx_ts_vld_sync | `tx_ts_vld_sync` |
| `本層邏輯` | `u_ptp_calc` | first_dly_rx_dpll_en, first_sync_rx_dpll_en | `first_dly_rx_dpll_en`、`first_sync_rx_dpll_en` |
| `本層邏輯` | `u_ptp_timer` | latch_sync | `latch_sync` |
| `本層邏輯` | `其他（輸出）` | o_ptp_en_sync_rx | `o_ptp_en_sync_rx` |

</details>

## 本目錄的其他頁面

- [`ptp_ingress`](ptp_ingress.md)
- [`ptp_dly`](ptp_dly.md)
- [`ptp_calc`](ptp_calc.md)
- [`ptp_egress`](ptp_egress.md)
