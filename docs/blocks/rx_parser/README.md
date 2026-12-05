# `rx_parser`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/rx_parser/rx_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)（866 行）。上層：[`HOLOLINK_top`](../README.md)（`rx_parser`）。行為說明見 [rx_parser](../../modules/rx_parser.md)。

每個 host 埠一份。資料整包進 `u_axis_inp_buffer`（store-and-forward），同時 `axis_to_hdr` 抽出前 58 byte 做欄位抽取與分類，結果與 IPv4 checksum、FCS 分別排進 `hdr_buffer`、`ipv4_buffer`、`fcs_buffer`；三者都有資料時讀出控制放行一個封包，經 `u_vlan_remove` 剝 VLAN 後依分類送到 STX / PTP / LS / Bridge。

[![rx_parser block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

連到多個 instance、沒有畫出的訊號：`hdr_dout`（hdr_buffer → 6 個）。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L166-L172) | [s_apb_reg](../lib/s_apb_reg.md) |
| `axis_to_hdr` | `axis_to_vec` |  | [L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L216-L219) |  |
| `ipv4_buffer` | `sc_fifo` |  | [L381](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L381-L384) |  |
| `fcs_buffer` | `sc_fifo` |  | [L401](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L401-L404) |  |
| `hdr_buffer` | `sc_fifo` |  | [L567](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L567-L570) |  |
| `u_roce_ack` | `roce_ack` | if（ENABLE_ROCE_ACK） | [L601](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L601-L608) | [roce_ack](roce_ack.md) |
| `u_axis_inp_buffer` | `axis_buffer` |  | [L672](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L672-L679) | [axis_buffer](../lib/axis_buffer.md) |
| `u_vlan_remove` | `axis_remove` | else | [L746](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L746-L751) | [axis_remove](../lib/axis_remove.md) |
| `u_axis_out_buffer` | `axis_buffer` |  | [L785](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L785-L794) | [axis_buffer](../lib/axis_buffer.md) |
| `u_ls_axis_reg` | `axis_reg` |  | [L817](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L817-L819) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_roce_ack` | `讀出控制・分流` | ack_empty | `ack_empty` |
| `u_roce_ack` | `u_vlan_remove` | buf_axis_tvalid | `buf_axis_tvalid` |
| `u_roce_ack` | `u_axis_out_buffer` | buf_rmv_axis_tvalid | `buf_rmv_axis_tvalid` |
| `u_axis_inp_buffer` | `u_vlan_remove` | axis | `buf_axis_tdata`、`buf_axis_tkeep`、`buf_axis_tlast`、`buf_axis_tvalid` |
| `u_axis_inp_buffer` | `u_axis_out_buffer` | axis | `buf_rmv_axis_tdata`、`buf_rmv_axis_tkeep`、`buf_rmv_axis_tlast`、`buf_rmv_axis_tvalid` |
| `u_axis_inp_buffer` | `o_btx_axis_*（輸出）` | axis | `o_btx_axis_tdata`、`o_btx_axis_tkeep`、`o_btx_axis_tlast`、`o_btx_axis_tvalid` |
| `u_axis_inp_buffer` | `o_ptp_axis_*（輸出）` | axis | `o_ptp_axis_tdata`、`o_ptp_axis_tkeep`、`o_ptp_axis_tlast`、`o_ptp_axis_tvalid` |
| `u_axis_inp_buffer` | `o_stx_axis_*（輸出）` | axis | `o_stx_axis_tdata`、`o_stx_axis_tkeep`、`o_stx_axis_tlast`、`o_stx_axis_tvalid` |
| `u_axis_out_buffer` | `fcs_buffer` | buf_rls_afull | `buf_rls_afull` |
| `u_vlan_remove` | `u_axis_out_buffer` | axis | `buf_rmv_axis_tdata`、`buf_rmv_axis_tkeep`、`buf_rmv_axis_tlast`、`buf_rmv_axis_tuser`、`buf_rmv_axis_tvalid`、`is_ls` |
| `u_vlan_remove` | `o_btx_axis_*（輸出）` | axis | `o_btx_axis_tdata`、`o_btx_axis_tkeep`、`o_btx_axis_tlast`、`o_btx_axis_tuser`、`o_btx_axis_tvalid` |
| `u_vlan_remove` | `o_ptp_axis_*（輸出）` | axis | `o_ptp_axis_tdata`、`o_ptp_axis_tkeep`、`o_ptp_axis_tlast`、`o_ptp_axis_tuser`、`o_ptp_axis_tvalid` |
| `u_vlan_remove` | `o_stx_axis_*（輸出）` | axis | `o_stx_axis_tdata`、`o_stx_axis_tkeep`、`o_stx_axis_tlast`、`o_stx_axis_tvalid` |
| `u_vlan_remove` | `其他（輸出）` | o_dest_info | `o_dest_info` |
| `u_reg_map` | `u_roce_ack` | cfg_ack_ctrl | `cfg_ack_ctrl` |
| `fcs_buffer` | `讀出控制・分流` | fcs_empty | `fcs_empty` |
| `fcs_buffer` | `u_vlan_remove` | buf_axis_tvalid | `buf_axis_tvalid` |
| `fcs_buffer` | `u_axis_out_buffer` | buf_rmv_axis_tvalid, ls_afull_iserr | `buf_rmv_axis_tvalid`、`ls_afull_iserr` |
| `axis_to_hdr` | `u_roce_ack` | 5 條訊號 | `bth_hdr_i`、`eth_hdr_i`、`hdr_valid`、`ip_hdr_i`、`udp_hdr_i` |
| `hdr_buffer` | `讀出控制・分流` | hdr_empty | `hdr_empty` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `APB（輸入）` | `u_roce_ack` | APB | `i_apb_m2s_qp_ram` |
| `i_axis_rx_*（輸入）` | `axis_to_hdr` | axis | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `i_axis_rx_*（輸入）` | `u_axis_inp_buffer` | axis | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `i_axis_rx_*（輸入）` | `fcs_buffer` | axis +1 | `fcs_err_data`、`i_axis_rx_tlast`、`i_axis_rx_tvalid` |
| `其他（輸入）` | `欄位抽取・分類・IPv4 checksum` | i_dev_ip_addr, i_dev_mac_addr | `i_dev_ip_addr`、`i_dev_mac_addr` |
| `其他（輸入）` | `u_roce_ack` | i_stx_ready | `i_stx_ready` |
| `ipv4_buffer` | `讀出控制・分流` | ipv4_empty | `ipv4_empty` |
| `ipv4_buffer` | `u_vlan_remove` | buf_axis_tvalid | `buf_axis_tvalid` |
| `ipv4_buffer` | `u_axis_out_buffer` | buf_rmv_axis_tvalid | `buf_rmv_axis_tvalid` |
| `u_roce_ack` | `o_ack_axis_*（輸出）` | axis | `o_ack_axis_tdata`、`o_ack_axis_tkeep`、`o_ack_axis_tlast`、`o_ack_axis_tuser`、`o_ack_axis_tvalid` |
| `u_ls_axis_reg` | `o_ls_axis_*（輸出）` | axis | `o_ls_axis_tdata`、`o_ls_axis_tkeep`、`o_ls_axis_tlast`、`o_ls_axis_tuser`、`o_ls_axis_tvalid` |
| `u_axis_out_buffer` | `u_ls_axis_reg` | axis | `rls_axis_tdata`、`rls_axis_tkeep`、`rls_axis_tlast`、`rls_axis_tuser`、`rls_axis_tvalid` |
| `讀出控制・分流` | `u_roce_ack` | 3 條訊號 | `ack_pkt_done`、`ack_pkt_is_err`、`hdr_rden` |
| `欄位抽取・分類・IPv4 checksum` | `u_roce_ack` | axis +1 | `is_stx`、`r_is_vlan`、`r_vlan_tci` |
| `欄位抽取・分類・IPv4 checksum` | `hdr_buffer` | hdr_din, proc_pipeline | `hdr_din`、`proc_pipeline` |
| `讀出控制・分流` | `hdr_buffer` | hdr_rden | `hdr_rden` |
| `讀出控制・分流` | `ipv4_buffer` | hdr_rden | `hdr_rden` |
| `欄位抽取・分類・IPv4 checksum` | `ipv4_buffer` | parser_ipv4_chksum_iserr, proc_pipeline | `parser_ipv4_chksum_iserr`、`proc_pipeline` |
| `讀出控制・分流` | `fcs_buffer` | hdr_rden | `hdr_rden` |
| `欄位抽取・分類・IPv4 checksum` | `其他（輸出）` | o_ptp_sync_msg | `o_ptp_sync_msg` |
| `讀出控制・分流` | `o_stx_axis_*（輸出）` | axis | `o_stx_axis_tuser` |
| `暫存器・統計` | `u_reg_map` | stat_reg | `stat_reg` |

</details>

## 本目錄的其他頁面

- [`roce_ack`](roce_ack.md)
