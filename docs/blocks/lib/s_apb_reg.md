# `s_apb_reg`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv)（220 行）。上層：[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`u_reg_map`）、[`data_gen`](../data_gen/README.md)（`u_s_data_gen_apb_reg`）、[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_reg_map`）、[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`u_reg_map`）、[`eth_pkt`](../eth_pkt/README.md)（`u_reg_map`）、[`glb_ctrl_top`](../glb_ctrl_top/README.md)（`u_reg_map`）、[`i2c_ctrl_fsm`](../i2c_ctrl_fsm/README.md)（`u_reg_map`）、[`packetizer_top`](../packetizer_top/README.md)（`u_reg_map`）、[`ptp_top`](../ptp_top/README.md)（`u_reg_map`）、[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_reg_map`）、[`rx_parser`](../rx_parser/README.md)（`u_reg_map`）、[`tx_stream_buffer`](../tx_stream_buffer/README.md)（`u_sensor_tx_data_regs`）、[`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md)（`u_reg_map`）、[`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)（`u_reg_map`）。行為說明見 [lib](../../modules/lib.md)。

[![s_apb_reg block view](s_apb_reg.svg)](s_apb_reg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_ctrl_cdc` | `reg_cdc` | for（i<N_CTRL）；else | [L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L173-L175) |  |
| `u_ctrl_cdc` | `reg_cdc` | for（i<N_STAT）；else | [L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L203) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `u_ctrl_cdc` | i_stat | `i_stat` |
| `u_ctrl_cdc` | `其他（輸出）` | o_ctrl | `o_ctrl` |
| `本層邏輯` | `u_ctrl_cdc` | reg_ctrl、reg_wdval | `reg_ctrl`、`reg_wdval` |

</details>
