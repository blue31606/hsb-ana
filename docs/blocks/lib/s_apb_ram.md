# `s_apb_ram`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv)（185 行）。上層：[`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)（`u_config_ram`）、[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_config_ram`）、[`roce_ack`](../rx_parser/roce_ack.md)（`u_host_qp_ram`）。

[![s_apb_ram block view](s_apb_ram.svg)](s_apb_ram.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_wr_en_sync` | `data_sync` |  | [L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L108-L112) |  |
| `u_rd_en_sync` | `data_sync` |  | [L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L119-L123) |  |
| `u_rdy_sync` | `data_sync` |  | [L141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L141-L145) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | i_addr 等 4 條 | `i_addr`、`i_rd_en`、`i_wr_data`、`i_wr_en` |
| `u_rd_en_sync` | `其他（輸出）` | o_rd_data_valid | `o_rd_data_valid` |
| `u_wr_en_sync` | `其他（輸出）` | o_rd_data_valid | `o_rd_data_valid` |
| `本層邏輯` | `其他（輸出）` | o_rd_data | `o_rd_data` |
| `本層邏輯` | `u_rd_en_sync` | reg_rden | `reg_rden` |
| `本層邏輯` | `u_rdy_sync` | reg_rdy_prev | `reg_rdy_prev` |
| `本層邏輯` | `u_wr_en_sync` | reg_wren | `reg_wren` |

</details>
