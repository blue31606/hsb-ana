# `i2c_ctrl_fsm`

位置：[`HOLOLINK_top`](../README.md) › **`i2c_ctrl_fsm`**（`i2c_ctrl_inst`）

## 功能綜觀

I2C 主控制器（定義 `I2C_INST` 時存在）。軟體在資料緩衝寫好一筆交易（裝置位址、寫入 byte 數、讀取 byte 數）後啟動，本模組把交易拆成一連串 byte 命令交給 `i2c` byte 層執行，讀回的資料寫回緩衝；完成時送出事件。

## 方塊圖

[![i2c_ctrl_fsm block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | I2C 控制器的 APB 暫存器：除頻值、裝置位址、讀寫長度等設定，以及忙碌 / 完成 / NACK 狀態。 |
| `data_buffer` | [`dp_ram`](../lib/dp_ram.md) | 資料緩衝 RAM：APB 寫入要送出的資料，I2C 讀回的資料也寫回這裡供 APB 讀取。 |
| `i2c_ctrl_byte_inst` | [`i2c`](i2c.md) | I2C byte 層：產生 START / STOP、逐位元收送一個 byte 與 ACK… |
| 本層邏輯：本層邏輯 | — | I2C 交易層：把軟體寫在 data buffer 裡的一筆交易（裝置位址、要寫的 byte 數、要讀的 byte 數）拆成一連串 byte… |

### `u_reg_map`（s_apb_reg）

I2C 控制器的 APB 暫存器：除頻值、裝置位址、讀寫長度等設定，以及忙碌 / 完成 / NACK 狀態。

### `data_buffer`（dp_ram）

資料緩衝 RAM：APB 寫入要送出的資料，I2C 讀回的資料也寫回這裡供 APB 讀取。

### `i2c_ctrl_byte_inst`（i2c）

I2C byte 層：產生 START / STOP、逐位元收送一個 byte 與 ACK，驅動 SCL / SDA 的 open-drain 致能。

### 本層邏輯：本層邏輯

I2C 交易層：把軟體寫在 data buffer 裡的一筆交易（裝置位址、要寫的 byte 數、要讀的 byte 數）拆成一連串 byte 命令交給 `i2c_ctrl_byte_inst`。`ctrl_reg[0][0]` 且 `i_start` 時開始：先送裝置位址（10 bit 位址多一個 `I2C_10b_DEV_ADDR`），寫 `num_wr_bytes` 個 byte；若還要讀，送 repeated start + 位址（`I2C_RS_DEV_ADDR`），再讀 `num_rd_bytes` 個 byte，最後一個讀取 byte 回 NACK（`ack_in`）並送 STOP。狀態只在 byte 層回報完成（`ack_rise`）時前進；寫入時從端 NACK 進 `I2C_PERI_NACK` 記錄錯誤並結束，arbitration lost 直接到 DONE。可連續做 `num_trans` 筆交易。讀回的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`）；交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 讀寫。`o_busy` 同時放在狀態暫存器 bit 0。

## 運作機制

一次交易：送裝置位址（寫）→ 寫 `num_wr_bytes` → 若 `num_rd_bytes > 0`，repeated start 送裝置位址（讀）→ 讀 `num_rd_bytes`。

`eeprom_info` 開機時也用這組暫存器讀 EEPROM（裝置位址 0x50），見 [boot_and_reset.md](../sys_init/README.md)。

### I2C 交易狀態機

```mermaid
stateDiagram-v2
  [*] --> IDLE
  IDLE --> DEV_ADDR: start、wr > 0（10-bit 先經 10b_DEV_ADDR）
  IDLE --> RS_DEV_ADDR: start、wr = 0（10-bit 先經 RS_10b_DEV_ADDR）
  DEV_ADDR --> WRITE
  WRITE --> RS_DEV_ADDR: 寫完、rd > 0
  WRITE --> DONE: 寫完、rd = 0
  RS_DEV_ADDR --> READ
  READ --> DONE: 讀完（最後一個 byte 回 NACK）
  WRITE --> PERI_NACK: 對方 NACK
  DEV_ADDR --> PERI_NACK: 對方 NACK
  PERI_NACK --> DONE
  DONE --> IDLE: 還有 num_trans，或 start 已清 0
```

| 項目 | 行為 | 原始碼 |
|---|---|---|
| 啟動條件 | `ctrl[0] = 1` 且 `cmd_valid`；`num_trans ≠ 0` 時要求 `num_wr_bytes ≥ num_rd_bytes` |  |
| 狀態前進 | 位元引擎每完成一個 byte（`cmd_ack` 上升緣）前進一次 |  |
| 對方 NACK | 寫入階段收到 NACK → `PERI_NACK` → STOP，`status[3]` |  |
| 讀取 | 最後一個 byte 回 NACK（`ack_in`），之後 STOP |  |
| 資料緩衝 | 128 word（512 byte）BRAM。寫入資料從 byte 0 依序取出；**讀回的資料也從 byte 0 寫回**，覆蓋原本的寫入資料 |  |
| `num_trans` | 一次啟動執行多筆相同格式的交易，緩衝指標不歸 0，依序使用後面的 byte |  |
| busy 期間讀緩衝 | 讀回 0 |  |

**位元引擎**（`i2c.sv`）：每個 SCL 週期分 4 個相位（`pcnt`），每個相位約 `clk_cnt / 2` 個 APB 時脈，所以

```
f_SCL ≈ f_APB / (2 × clk_cnt)
```

SCL 頻率由 `clk_cnt` 與 APB 時脈決定；0x10 的 stretch 逾時以 APB 週期計。對方拉低 SCL（clock stretching）時分頻計數暫停。

**逾時**：交易中 SDA 低、SCL 低或位元組傳送中，`timeout_cnt` 都會累加；到達 0x10 的值（預設 5,000,000 個 APB 時脈 ≈ 256 ms）時設 `al`，FSM 直接回 `IDLE` / `DONE`。**`status[2]`「arbitration lost」實際上是這個逾時**，RTL 沒有多 master 仲裁偵測。

## 暫存器

[暫存器位址與欄位](i2c_ctrl_fsm-regs.md)：`u_reg_map`，共 8 個暫存器。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`i2c_ctrl_inst`）
