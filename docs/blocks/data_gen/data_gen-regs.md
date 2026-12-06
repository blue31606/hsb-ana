# `data_gen`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`data_gen`](README.md) › **暫存器**

## 概要

`data_gen` 的 APB 暫存器：`u_s_data_gen_apb_reg`（s_apb_reg）。基底：`0x01000100`（Sensor RX Data Generator）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](data_gen-regs.svg)](data_gen-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_s_data_gen_apb_reg`（s_apb_reg）

[原始碼 L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L105)。參數：`N_CTRL = sen_rx_data_gen_nctrl`（= 10）、`N_STAT = sen_rx_data_gen_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`R_CTRL = 48`。

**位址對照表**：基底 `0x01000100`（Sensor RX Data Generator）。控制字從偏移 0x00 起，狀態字從 0xC0 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x01000100` | `0x00` | `sen_rx_data_gen_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x01000104` | `0x04` | `sen_rx_data_gen_ena` | RW | `0x00000000` | [0] | `ctrl_reg[sen_rx_data_gen_ena]` → [`data_gen_ena`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L86) |  |
|  |  |  |  |  | [1] | `ctrl_reg[sen_rx_data_gen_ena]` → [`cont_mode`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L87) |  |
| `0x01000108` | `0x08` | `sen_rx_data_gen_mode` | RW | `0x00000000` | [1:0] | `ctrl_reg[sen_rx_data_gen_mode]` → [`prbs_mode`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L88) |  |
|  |  |  |  |  | [1:0] | `ctrl_reg[sen_rx_data_gen_mode]` → [`cnt_mode`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L89) |  |
| `0x0100010C` | `0x0C` | `sen_rx_data_gen_size` | RW | `0x00000000` | [31:0] | `ctrl_reg[sen_rx_data_gen_size]` → [`data_gen_size`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L90) |  |
| `0x01000110` | `0x10` | `sen_rx_data_gen_output_rate` | RW | `0x00000000` | [15:0] | `ctrl_reg[sen_rx_data_gen_output_rate]` → [`output_div`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L91) |  |
| `0x01000114` | `0x14` | `sen_rx_data_gen_pps_sync` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x01000124` | `0x24` | `sen_rx_prbs_seed` | RW | `0x00000000` | [31:0] | `ctrl_reg[sen_rx_prbs_seed]` → [`prbs_seed`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L93) |  |

`N_CTRL` = 10（RTL 用到 5 個）、`N_STAT` = 1（RTL 用到 0 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0100_0100` | [Sensor RX Data Generator](../data_gen/README.md#暫存器) | `data_gen` | 0x1_0000 / SIF RX（SENSOR_RX_IF_INST 個） | 7 |
