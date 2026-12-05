# `axis_buffer`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_buffer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv)（535 行）。上層：[`data_gen`](../data_gen/README.md)（`u_axis_buffer`）、[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`u_axis_buffer`）、[`virtual_port`](../packetizer_top/virtual_port.md)（`axis_buffer`）、[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`u_axis_buffer`）、[`roce_ack`](../rx_parser/roce_ack.md)（`u_axis_out_buffer`）、[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_axis_hif_rx_buffer`、`u_axis_hif_tx_buffer`、`u_axis_sif_tx_buffer`）、[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_axis_buffer`）、[`rx_parser`](../rx_parser/README.md)（`u_axis_inp_buffer`、`u_axis_out_buffer`）、[`HOLOLINK_top`](../README.md)（`u_axis_sif_rx_buffer`）。行為說明見 [ref_design](../../modules/ref_design.md)。

[![axis_buffer block view](axis_buffer.svg)](axis_buffer.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_axis_in_gearbox` | `axis_gearbox` |  | [L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L90-L94) |  |
| `axis_buffer_cdc` | `dc_fifo_stub` | if（DUAL_CLOCK == 1） | [L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L142-L149) | [dc_fifo_stub](dc_fifo_stub.md) |
| `axis_buffer_sc` | `sc_fifo` | if（DUAL_CLOCK == 0） | [L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L172-L178) |  |
| `u_pkt_cnt_sync` | `data_sync` | if `g_wait2send`（WAIT2SEND）；if `g_dual_clock`（DUAL_CLOCK == 1） | [L301](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L301-L305) |  |
| `latency_buffer` | `dc_fifo_stub` | if（LATENCY_CNT > 0）；if（DUAL_CLOCK == 1） | [L390](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L390-L393) | [dc_fifo_stub](dc_fifo_stub.md) |
| `u_latency_cdc` | `reg_cdc` | if（LATENCY_CNT > 0）；if（DUAL_CLOCK == 1） | [L415](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L415-L418) |  |
| `latency_buffer` | `sc_fifo` | if（LATENCY_CNT > 0）；if（DUAL_CLOCK == 0） | [L430](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L430-L433) |  |
| `u_axis_reg` | `axis_reg` |  | [L470](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L470-L473) |  |
| `u_axis_out_gearbox` | `axis_gearbox` |  | [L494](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L494-L499) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `latency_buffer` | `latency_buffer` | rden_latency | `rden_latency` |
| `latency_buffer` | `latency_buffer` | rden_latency | `rden_latency` |
| `axis_buffer_cdc` | `其他（輸出）` | 4 條訊號 | `o_fifo_aempty`、`o_fifo_afull`、`o_fifo_empty`、`o_fifo_full` |
| `axis_buffer_sc` | `其他（輸出）` | 4 條訊號 | `o_fifo_aempty`、`o_fifo_afull`、`o_fifo_empty`、`o_fifo_full` |
| `axis_buffer_cdc` | `latency_buffer` | 3 條訊號 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_cdc` | `latency_buffer` | 3 條訊號 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_sc` | `latency_buffer` | 3 條訊號 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_sc` | `latency_buffer` | 3 條訊號 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_cdc` | `u_axis_reg` | 5 條訊號 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_sc` | `u_axis_reg` | 5 條訊號 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_cdc` | `axis_buffer_sc` | fifo_rden | `fifo_rden` |
| `axis_buffer_sc` | `axis_buffer_cdc` | fifo_rden | `fifo_rden` |
| `u_axis_in_gearbox` | `axis_buffer_cdc` | fifo_din, fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `axis_buffer_sc` | fifo_din, fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `本層邏輯` | axis | `gbx_axis_tkeep` |
| `u_axis_in_gearbox` | `latency_buffer` | wren_latency | `wren_latency` |
| `u_axis_in_gearbox` | `latency_buffer` | wren_latency | `wren_latency` |
| `i_axis_rx_*（輸入）` | `u_axis_in_gearbox` | axis | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `u_pkt_cnt_sync` | `本層邏輯` | in_pkt_cnt_gray_sync | `in_pkt_cnt_gray_sync` |
| `u_latency_cdc` | `latency_buffer` | latency_offset_in | `latency_offset_in` |
| `u_latency_cdc` | `latency_buffer` | latency_offset_in | `latency_offset_in` |
| `latency_buffer` | `本層邏輯` | latency_offset_out, rdval_latency | `latency_offset_out`、`rdval_latency` |
| `latency_buffer` | `本層邏輯` | latency_offset_out, rdval_latency | `latency_offset_out`、`rdval_latency` |
| `u_axis_out_gearbox` | `o_axis_tx_*（輸出）` | axis | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `u_axis_reg` | `u_axis_out_gearbox` | axis | `reg_axis_tdata`、`reg_axis_tlast`、`reg_axis_tuser`、`reg_axis_tvalid` |
| `u_axis_reg` | `本層邏輯` | axis | `reg_axis_tkcnt` |
| `本層邏輯` | `u_pkt_cnt_sync` | in_pkt_cnt_gray_r | `in_pkt_cnt_gray_r` |
| `本層邏輯` | `u_latency_cdc` | latency_cnt | `latency_cnt` |
| `本層邏輯` | `u_axis_out_gearbox` | axis | `reg_axis_tkeep` |
| `u_axis_reg` | `latency_buffer` | rden_latency | `rden_latency` |
| `u_axis_reg` | `latency_buffer` | rden_latency | `rden_latency` |

</details>
