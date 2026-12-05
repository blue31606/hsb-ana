# `i2c_ctrl_fsm`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv)（379 行）。上層：[`HOLOLINK_top`](../README.md)（`i2c_ctrl_inst`）。

[![i2c_ctrl_fsm block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L59-L65) | [s_apb_reg](../lib/s_apb_reg.md) |
| `data_buffer` | `dp_ram` |  | [L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L192-L197) |  |
| `i2c_ctrl_byte_inst` | `i2c` |  | [L241](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L241) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i2c_ctrl_byte_inst` | `本層邏輯` | ack_out 等 3 條 | `ack_out`、`i2c_al`、`i2c_busy` |
| `i2c_ctrl_byte_inst` | `其他（輸出）` | o_data 等 4 條 | `o_data`、`o_data_valid`、`scl_o`、`sda_o` |
| `u_reg_map` | `i2c_ctrl_byte_inst` | din 等 3 條 | `din`、`i2c_scl_timeout`、`start` |
| `u_reg_map` | `其他（輸出）` | o_bus_en | `o_bus_en` |
| `data_buffer` | `i2c_ctrl_byte_inst` | din | `din` |
| `APB（輸入）` | `u_reg_map` | APB | `ctrl_apb_m2s` |
| `其他（輸入）` | `本層邏輯` | i_start | `i_start` |
| `i2c_ctrl_byte_inst` | `u_reg_map` | stat_reg | `stat_reg` |
| `其他（輸入）` | `i2c_ctrl_byte_inst` | scl_i、sda_i | `scl_i`、`sda_i` |
| `本層邏輯` | `i2c_ctrl_byte_inst` | ack_in 等 4 條 | `ack_in`、`read`、`stop`、`write` |
| `本層邏輯` | `data_buffer` | db_addr 等 3 條 | `db_addr`、`db_wr_data`、`db_wr_en` |
| `本層邏輯` | `其他（輸出）` | o_busy | `o_busy` |

</details>
