# `pulse_sync`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/misc/pulse_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv)（101 行）。上層：[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`int_det_sync_inst`）、[`packetizer_top`](../packetizer_top/README.md)（`u_sof_sync`、`u_eof_sync`）、[`virtual_port`](../packetizer_top/virtual_port.md)（`u_in_is_last_sync`）、[`ptp_top`](../ptp_top/README.md)（`u_tx_vld_pulse_sync`）、[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`u_pkt_cnt_sync`）。行為說明見 [lib](../../modules/lib.md)。

[![pulse_sync block view](pulse_sync.svg)](pulse_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_cdc_reset_handshake` | `cdc_reset_handshake` |  | [L41](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L41) | [cdc_reset_handshake](cdc_reset_handshake.md) |
| `src_pulse_to_dst_sync` | `data_sync` |  | [L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L73-L77) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_cdc_reset_handshake` | `本層邏輯` | dst_init_done、src_init_done | `dst_init_done`、`src_init_done` |
| `src_pulse_to_dst_sync` | `本層邏輯` | dst_pulse_sync | `dst_pulse_sync` |
| `其他（輸入）` | `本層邏輯` | i_src_pulse | `i_src_pulse` |
| `本層邏輯` | `其他（輸出）` | o_dst_pulse | `o_dst_pulse` |
| `本層邏輯` | `src_pulse_to_dst_sync` | src_pulse_reg | `src_pulse_reg` |

</details>
