# `axis_buffer`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_buffer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv)（535 行）。上層：[`data_gen`](../data_gen/README.md)（`u_axis_buffer`）、[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`u_axis_buffer`）、[`virtual_port`](../packetizer_top/virtual_port.md)（`axis_buffer`）、[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`u_axis_buffer`）、[`roce_ack`](../rx_parser/roce_ack.md)（`u_axis_out_buffer`）、[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_axis_hif_rx_buffer`、`u_axis_hif_tx_buffer`、`u_axis_sif_tx_buffer`）、[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_axis_buffer`）、[`rx_parser`](../rx_parser/README.md)（`u_axis_inp_buffer`、`u_axis_out_buffer`）、[`HOLOLINK_top`](../README.md)（`u_axis_sif_rx_buffer`）。行為說明見 [ref_design](../../modules/ref_design.md)。

[![axis_buffer block view](axis_buffer.svg)](axis_buffer.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節：路徑與 WAIT2SEND

寬度只在兩端轉換（輸入端放寬、輸出端縮窄），中間 FIFO 可單時脈或跨時脈；`WAIT2SEND` 用寫入與讀出兩端的封包計數判斷FIFO 裡有沒有完整封包。

[![路徑與 WAIT2SEND](axis_buffer_path.svg)](axis_buffer_path.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_axis_in_gearbox` | `axis_gearbox` |  | [L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L90-L94) |  |
| `axis_buffer_cdc` | `dc_fifo_stub` | if（DUAL_CLOCK == 1） | [L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L142-L149) | [dc_fifo_stub](dc_fifo_stub.md) |
| `axis_buffer_sc` | `sc_fifo` | if（DUAL_CLOCK == 0） | [L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L172-L178) |  |
| `u_pkt_cnt_sync` | `data_sync` | if `g_wait2send`（WAIT2SEND）；if `g_dual_clock`（DUAL_CLOCK == 1） | [L301](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L301-L305) |  |
| `latency_buffer` | `dc_fifo_stub` | if（LATENCY_CNT > 0）；if（DUAL_CLOCK == 1） | [L390](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L390-L393) | [dc_fifo_stub](dc_fifo_stub.md) |
| `u_latency_cdc` | `reg_cdc` | if（LATENCY_CNT > 0）；if（DUAL_CLOCK == 1） | [L415](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L415-L418) |  |
| `latency_buffer` | `sc_fifo` | if（LATENCY_CNT > 0）；if（DUAL_CLOCK == 0） | [L430](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L430-L433) |  |
| `u_axis_reg` | `axis_reg` |  | [L470](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L470-L473) | [axis_reg](axis_reg.md) |
| `u_axis_out_gearbox` | `axis_gearbox` |  | [L494](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L494-L499) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `latency_buffer` | `latency_buffer` | rden_latency | `rden_latency` |
| `latency_buffer` | `latency_buffer` | rden_latency | `rden_latency` |
| `axis_buffer_cdc` | `其他（輸出）` | o_fifo_aempty 等 4 條 | `o_fifo_aempty`、`o_fifo_afull`、`o_fifo_empty`、`o_fifo_full` |
| `axis_buffer_sc` | `其他（輸出）` | o_fifo_aempty 等 4 條 | `o_fifo_aempty`、`o_fifo_afull`、`o_fifo_empty`、`o_fifo_full` |
| `axis_buffer_cdc` | `latency_buffer` | latency_offset_in 等 3 條 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_cdc` | `latency_buffer` | latency_offset_in 等 3 條 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_sc` | `latency_buffer` | latency_offset_in 等 3 條 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_sc` | `latency_buffer` | latency_offset_in 等 3 條 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_cdc` | `u_axis_reg` | cdc_axis_tdata 等 5 條 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_sc` | `u_axis_reg` | cdc_axis_tdata 等 5 條 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_cdc` | `axis_buffer_sc` | fifo_rden | `fifo_rden` |
| `axis_buffer_sc` | `axis_buffer_cdc` | fifo_rden | `fifo_rden` |
| `u_axis_in_gearbox` | `axis_buffer_cdc` | fifo_din、fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `axis_buffer_sc` | fifo_din、fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `本層邏輯` | gbx_axis_* | `gbx_axis_tkeep` |
| `u_axis_in_gearbox` | `latency_buffer` | wren_latency | `wren_latency` |
| `u_axis_in_gearbox` | `latency_buffer` | wren_latency | `wren_latency` |
| `i_axis_rx_*（輸入）` | `u_axis_in_gearbox` | i_axis_rx_* | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `u_pkt_cnt_sync` | `本層邏輯` | in_pkt_cnt_gray_sync | `in_pkt_cnt_gray_sync` |
| `u_latency_cdc` | `latency_buffer` | latency_offset_in | `latency_offset_in` |
| `u_latency_cdc` | `latency_buffer` | latency_offset_in | `latency_offset_in` |
| `latency_buffer` | `本層邏輯` | latency_offset_out、rdval_latency | `latency_offset_out`、`rdval_latency` |
| `latency_buffer` | `本層邏輯` | latency_offset_out、rdval_latency | `latency_offset_out`、`rdval_latency` |
| `u_axis_out_gearbox` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `u_axis_reg` | `u_axis_out_gearbox` | reg_axis_* | `reg_axis_tdata`、`reg_axis_tlast`、`reg_axis_tuser`、`reg_axis_tvalid` |
| `u_axis_reg` | `本層邏輯` | reg_axis_tkcnt_* | `reg_axis_tkcnt` |
| `本層邏輯` | `u_pkt_cnt_sync` | in_pkt_cnt_gray_r | `in_pkt_cnt_gray_r` |
| `本層邏輯` | `u_latency_cdc` | latency_cnt | `latency_cnt` |
| `本層邏輯` | `u_axis_out_gearbox` | reg_axis_* | `reg_axis_tkeep` |
| `u_axis_reg` | `latency_buffer` | rden_latency | `rden_latency` |
| `u_axis_reg` | `latency_buffer` | rden_latency | `rden_latency` |

</details>
