# `i2c_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`i2c_ctrl_fsm`](README.md) › **暫存器**

[![暫存器](i2c_ctrl_fsm-regs.svg)](i2c_ctrl_fsm-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L65](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L65)。參數：`N_CTRL = 6`、`N_STAT = 1`、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SAME_CLK = 1`。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x00` | 控制（RW） | `ctrl_reg[0]` | [L92](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L92) `assign fsm_start = ctrl_reg[0][0] && i_start;`<br/>[L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L93) `assign is_10b_addr = ctrl_reg[0][1];`<br/>[L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L94) `assign device_address = ctrl_reg[0][25:16];` |
| `0x04` | 控制（RW） | `ctrl_reg[1]` | [L95](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L95) `assign reg_bus_en = ctrl_reg[1][$clog2(NUM_INST):0];` |
| `0x08` | 控制（RW） | `ctrl_reg[2]` | [L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L96) `assign num_wr_bytes = ctrl_reg[2][15:0];`<br/>[L97](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L97) `assign num_rd_bytes = ctrl_reg[2][31:16];` |
| `0x0C` | 控制（RW） | `ctrl_reg[3]` | [L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L98) `assign clk_cnt = ctrl_reg[3][15:0];` |
| `0x10` | 控制（RW） | `ctrl_reg[4]` | [L99](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L99) `assign i2c_scl_timeout = ctrl_reg[4];` |
| `0x14` | 控制（RW） | `ctrl_reg[5]` | [L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L100) `assign num_trans = ctrl_reg[5][7:0];` |
| `0x80` | 狀態（RO） | `stat_reg[0]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L102) `assign stat_reg[0][0] = o_busy;`<br/>[L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L103) `assign stat_reg[0][1] = '0;`<br/>[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L104) `assign stat_reg[0][2] = i2c_al_err;` |

`N_CTRL` = 6（RTL 用到 6 個）、`N_STAT` = 1（RTL 用到 1 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0200` | [I2C](../i2c_ctrl_fsm/README.md#i2c) | `i2c_ctrl_fsm` | -（I2C_INST 條匯流排共用） | 8 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0300_0200` | `ctrl` | RW | `0x00000000` | [I2C](../i2c_ctrl_fsm/README.md#i2c) | [0] start、[1] 10-bit 位址、[25:16] 裝置位址 |
| `0x0300_0204` | `bus_en` | RW | `0x00000000` | [I2C](../i2c_ctrl_fsm/README.md#i2c) | 選擇匯流排 |
| `0x0300_0208` | `len` | RW | `0x00000000` | [I2C](../i2c_ctrl_fsm/README.md#i2c) | [15:0] 寫入 / [31:16] 讀取 byte 數 |
| `0x0300_020C` | `clk_cnt` | RW | `0x00000000` | [I2C](../i2c_ctrl_fsm/README.md#i2c) | [15:0] SCL 分頻 |
| `0x0300_0210` | `stretch_timeout` | RW | `0x004C4B40` | [I2C](../i2c_ctrl_fsm/README.md#i2c) | reset 5,000,000 |
| `0x0300_0214` | `num_trans` | RW | `0x00000000` | [I2C](../i2c_ctrl_fsm/README.md#i2c) | [7:0] |
| `0x0300_0280` | `status` | RO |  | [I2C](../i2c_ctrl_fsm/README.md#i2c) | [0] busy、[2] arbitration lost、[3] NACK、[4] done |
| `0x0300_0300` | `data` | RW |  | [I2C](../i2c_ctrl_fsm/README.md#i2c) | 資料緩衝 |
