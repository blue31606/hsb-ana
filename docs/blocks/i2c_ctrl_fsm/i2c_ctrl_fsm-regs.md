# `i2c_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`i2c_ctrl_fsm`](README.md) › **暫存器**

APB 位址與欄位，取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

## 區塊

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0200` | [I2C](../i2c_ctrl_fsm/README.md#i2c) | `i2c_ctrl_fsm` | -（I2C_INST 條匯流排共用） | 8 |

## 暫存器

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
