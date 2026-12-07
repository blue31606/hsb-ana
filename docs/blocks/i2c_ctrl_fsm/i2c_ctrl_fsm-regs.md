# `i2c_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`i2c_ctrl_fsm`](README.md) › **暫存器**

## 概要

`i2c_ctrl_fsm` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x03000200`（I2C）。每個 instance 一節：暫存器列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與它控制或反映的邏輯），RAM 列內容配置。
## 圖

[![暫存器](i2c_ctrl_fsm-regs.svg)](i2c_ctrl_fsm-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

**位址對照表**：基底 `0x03000200`（I2C）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x03000200` | `0x00` | `ctrl` | RW | `0x00000000` | [0] | `ctrl_reg[0]` → `fsm_start` | [0] start、[1] 10-bit 位址、[25:16] 裝置位址 |
|  |  |  |  |  | [1] | `ctrl_reg[0]` → `is_10b_addr` |  |
|  |  |  |  |  | [25:16] | `ctrl_reg[0]` → `device_address` |  |
| `0x03000204` | `0x04` | `bus_en` | RW | `0x00000000` | [$clog2(NUM_INST):0] | `ctrl_reg[1]` → `reg_bus_en` | 選擇匯流排 |
| `0x03000208` | `0x08` | `len` | RW | `0x00000000` | [15:0] | `ctrl_reg[2]` → `num_wr_bytes` | [15:0] 寫入 / [31:16] 讀取 byte 數 |
|  |  |  |  |  | [31:16] | `ctrl_reg[2]` → `num_rd_bytes` |  |
| `0x0300020C` | `0x0C` | `clk_cnt` | RW | `0x00000000` | [15:0] | `ctrl_reg[3]` → `clk_cnt` | [15:0] SCL 分頻 |
| `0x03000210` | `0x10` | `stretch_timeout` | RW | `0x004C4B40` | [31:0] | `ctrl_reg[4]` → `i2c_scl_timeout` | reset 5,000,000 |
| `0x03000214` | `0x14` | `num_trans` | RW | `0x00000000` | [7:0] | `ctrl_reg[5]` → `num_trans` | [7:0] |
| `0x03000280` | `0x80` | `status` | RO |  | [0] | `stat_reg[0]` ← `o_busy` | [0] busy、[2] arbitration lost、[3] NACK、[4] done |
|  |  |  |  |  | [1] | `stat_reg[0]` ← `'0` |  |
|  |  |  |  |  | [2] | `stat_reg[0]` ← `i2c_al_err` |  |
| `0x03000300` | `0x100` | `data` | RW |  |  | （RTL 沒有用到） | 資料緩衝 |

**`N_CTRL` = 6（RTL 用到 6 個）、`N_STAT` = 1（RTL 用到 1 個）。** 表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

**取自[暫存器總表](../system/registers.md)。** 多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0200` | [I2C](../i2c_ctrl_fsm/README.md) | `i2c_ctrl_fsm` | -（I2C_INST 條匯流排共用） | 8 |
