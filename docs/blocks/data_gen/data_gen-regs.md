# `data_gen`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`data_gen`](README.md) › **暫存器**

[![暫存器](data_gen-regs.svg)](data_gen-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_s_data_gen_apb_reg`（s_apb_reg）

[原始碼 L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L105)。參數：`N_CTRL = sen_rx_data_gen_nctrl`（= 10）、`N_STAT = sen_rx_data_gen_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`R_CTRL = 48`。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0xC0） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x04` | 控制（RW） | `ctrl_reg[sen_rx_data_gen_ena]` | [L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L86) `assign data_gen_ena = ctrl_reg[sen_rx_data_gen_ena][0];`<br/>[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L87) `assign cont_mode = ctrl_reg[sen_rx_data_gen_ena][1];` |
| `0x08` | 控制（RW） | `ctrl_reg[sen_rx_data_gen_mode]` | [L88](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L88) `assign prbs_mode = ctrl_reg[sen_rx_data_gen_mode][1:0] == 2'd0;`<br/>[L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L89) `assign cnt_mode = ctrl_reg[sen_rx_data_gen_mode][1:0] == 2'd1;` |
| `0x0C` | 控制（RW） | `ctrl_reg[sen_rx_data_gen_size]` | [L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L90) `assign data_gen_size = ctrl_reg[sen_rx_data_gen_size][31:0];` |
| `0x10` | 控制（RW） | `ctrl_reg[sen_rx_data_gen_output_rate]` | [L91](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L91) `assign output_div = ctrl_reg[sen_rx_data_gen_output_rate][15:0];` |
| `0x24` | 控制（RW） | `ctrl_reg[sen_rx_prbs_seed]` | [L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L93) `assign prbs_seed = ctrl_reg[sen_rx_prbs_seed];` |

`N_CTRL` = 10（RTL 用到 5 個）、`N_STAT` = 1（RTL 用到 0 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0100_0100` | [Sensor RX Data Generator](../data_gen/README.md#暫存器) | `data_gen` | 0x1_0000 / SIF RX（SENSOR_RX_IF_INST 個） | 7 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0100_0100` | [`sen_rx_data_gen_scratch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L267) | RW | `0x00000000` | [Sensor RX Data Generator](../data_gen/README.md#暫存器) |  |
| `0x0100_0104` | [`sen_rx_data_gen_ena`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L268) | RW | `0x00000000` | [Sensor RX Data Generator](../data_gen/README.md#暫存器) |  |
| `0x0100_0108` | [`sen_rx_data_gen_mode`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L269) | RW | `0x00000000` | [Sensor RX Data Generator](../data_gen/README.md#暫存器) |  |
| `0x0100_010C` | [`sen_rx_data_gen_size`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L270) | RW | `0x00000000` | [Sensor RX Data Generator](../data_gen/README.md#暫存器) |  |
| `0x0100_0110` | [`sen_rx_data_gen_output_rate`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L271) | RW | `0x00000000` | [Sensor RX Data Generator](../data_gen/README.md#暫存器) |  |
| `0x0100_0114` | [`sen_rx_data_gen_pps_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L272) | RW | `0x00000000` | [Sensor RX Data Generator](../data_gen/README.md#暫存器) |  |
| `0x0100_0124` | [`sen_rx_prbs_seed`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L273) | RW | `0x00000000` | [Sensor RX Data Generator](../data_gen/README.md#暫存器) |  |
