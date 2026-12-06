# `i2c_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`i2c_ctrl_fsm`](README.md) › **暫存器**

## 概要

`i2c_ctrl_fsm` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x03000200`（I2C）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](i2c_ctrl_fsm-regs.svg)](i2c_ctrl_fsm-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

[原始碼 L65](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L65)。參數：`N_CTRL = 6`、`N_STAT = 1`、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SAME_CLK = 1`。

**位址對照表**：基底 `0x03000200`（I2C）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x03000200` | `0x00` | `ctrl` | RW | `0x00000000` | [0] | `ctrl_reg[0]` → [`fsm_start`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L92) | [0] start、[1] 10-bit 位址、[25:16] 裝置位址 |
|  |  |  |  |  | [1] | `ctrl_reg[0]` → [`is_10b_addr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L93) |  |
|  |  |  |  |  | [25:16] | `ctrl_reg[0]` → [`device_address`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L94) |  |
| `0x03000204` | `0x04` | `bus_en` | RW | `0x00000000` | [$clog2(NUM_INST):0] | `ctrl_reg[1]` → [`reg_bus_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L95) | 選擇匯流排 |
| `0x03000208` | `0x08` | `len` | RW | `0x00000000` | [15:0] | `ctrl_reg[2]` → [`num_wr_bytes`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L96) | [15:0] 寫入 / [31:16] 讀取 byte 數 |
|  |  |  |  |  | [31:16] | `ctrl_reg[2]` → [`num_rd_bytes`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L97) |  |
| `0x0300020C` | `0x0C` | `clk_cnt` | RW | `0x00000000` | [15:0] | `ctrl_reg[3]` → [`clk_cnt`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L98) | [15:0] SCL 分頻 |
| `0x03000210` | `0x10` | `stretch_timeout` | RW | `0x004C4B40` | [31:0] | `ctrl_reg[4]` → [`i2c_scl_timeout`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L99) | reset 5,000,000 |
| `0x03000214` | `0x14` | `num_trans` | RW | `0x00000000` | [7:0] | `ctrl_reg[5]` → [`num_trans`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L100) | [7:0] |
| `0x03000280` | `0x80` | `status` | RO |  | [0] | `stat_reg[0]` ← [`o_busy`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L102) | [0] busy、[2] arbitration lost、[3] NACK、[4] done |
|  |  |  |  |  | [1] | `stat_reg[0]` ← [`'0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L103) |  |
|  |  |  |  |  | [2] | `stat_reg[0]` ← [`i2c_al_err`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L104) |  |
| `0x03000300` | `0x100` | `data` | RW |  |  | （RTL 沒有用到） | 資料緩衝 |

`N_CTRL` = 6（RTL 用到 6 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0200` | [I2C](../i2c_ctrl_fsm/README.md) | `i2c_ctrl_fsm` | -（I2C_INST 條匯流排共用） | 8 |
