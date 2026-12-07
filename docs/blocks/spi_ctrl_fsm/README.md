# `spi_ctrl_fsm`

位置：[`HOLOLINK_top`](../README.md) › **`spi_ctrl_fsm`**（`spi_ctrl_inst`）

## 功能綜觀

SPI 主控制器（定義 `SPI_INST` 時存在）。軟體在資料緩衝寫好一筆交易（命令、寫入、讀取、turnaround 長度）後啟動，本模組把交易拆成一連串 byte 命令交給 `spi` 位元層執行，讀回的資料寫回緩衝；完成時送出事件。

## 方塊圖

[![spi_ctrl_fsm block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | SPI 控制器的 APB 暫存器：除頻值、命令長度、致能等設定，以及忙碌 / 完成狀態。 |
| `data_buffer` | [`dp_ram`](../lib/dp_ram.md) | 資料緩衝 RAM：APB 寫入要送出的資料，SPI 讀回的資料也寫回這裡供 APB 讀取。 |
| `spi` | [`spi`](spi.md) | SPI 位元層：依設定產生 CS、SCLK，逐位元移出 / 移入 SDIO 資料。 |
| 本層邏輯：本層邏輯 | — | SPI 交易層：把軟體寫在 data buffer 裡的一筆交易（命令長度、寫入長度、讀取長度、turnaround 長度）拆成一連串 by… |

### `u_reg_map`（s_apb_reg）

SPI 控制器的 APB 暫存器：除頻值、命令長度、致能等設定，以及忙碌 / 完成狀態。

### `data_buffer`（dp_ram）

資料緩衝 RAM：APB 寫入要送出的資料，SPI 讀回的資料也寫回這裡供 APB 讀取。

### `spi`（spi）

SPI 位元層：依設定產生 CS、SCLK，逐位元移出 / 移入 SDIO 資料。

### 本層邏輯：本層邏輯

SPI 交易層：把軟體寫在 data buffer 裡的一筆交易（命令長度、寫入長度、讀取長度、turnaround 長度）拆成一連串 byte 命令交給 `spi`。`fsm_start` 時若設定合法就開始（`busy`，同時放在狀態暫存器 bit 0），否則設 `cmd_err`。狀態依序 SPI_CMD（送命令 / 位址 byte）→ SPI_WRITE（寫入資料 byte）→ SPI_TURN（需要時插入 turnaround）→ SPI_READ（讀取 byte）→ SPI_DONE，每個 byte 完成（`cmd_ack` 上升）才前進，`transaction_cnt` 計數已送的 byte，最後一個 byte 拉 `stop` 讓 CS 拉高。讀到的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`），交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 存取。

## 運作機制

交易分三段：命令（`num_cmd_bytes`）→ turnaround → 資料（寫或讀）。`num_wr_bytes < num_cmd_bytes` 時回報命令錯誤。

### SPI 交易狀態機

`IDLE → CMD → WRITE → TURN → READ → DONE`，各段長度為 0 時跳過。

| 項目 | 行為 |
|---|---|
| 命令段 | `num_cmd_bytes` 個 byte，固定單線；命令 byte 也算在 `num_wr_bytes` 內（`num_wr_bytes ≥ num_cmd_bytes`，否則 `status[1]`） |
| 寫入段 | 剩下的 `num_wr_bytes − num_cmd_bytes` 個 byte，線寬依 `0x0C[9:8]` |
| turnaround | `0x10[7:0]` 個時脈，用於 QSPI flash 的 dummy cycle |
| 讀取段 | `num_rd_bytes` 個 byte；讀取計數在命令段就開始累加，所以讀回資料放在緩衝區 `num_cmd_bytes` 之後 |
| CS | 第一個 SCK 邊緣前固定等 2 個 SCK 週期（`spi.sv` 註解） |

時脈：`prescaler` 是每個 SCK 半週期的 APB 時脈數減 1，`f_SCK = f_APB / (2 × (prescaler + 1))`。`spi_mode = {CPHA, CPOL}`。

命令段 `read = 1`，所以命令段期間 MISO 上的 byte 也會寫回緩衝區 byte `0 … num_cmd_bytes − 1`（蓋掉命令本身）；寫入段不擷取；讀取段的 byte 接著寫到 `num_cmd_bytes` 起的位置，也會蓋掉寫入段的資料。host 的 `spi_transaction` 從 offset `num_cmd_bytes` 讀回結果，與此一致。

**APB 讀緩衝區要先清 start。** ：`o_busy || fsm_start` 時 RAM 位址由 SPI 引擎控制，APB 讀到的是引擎目前的位址，不是 `paddr`。host 程式在讀回資料前寫 `control = 0` 並註明「Data doesn't show up until we clear done」，原因就在這裡。

## 暫存器

[暫存器位址與欄位](spi_ctrl_fsm-regs.md)：`u_reg_map`，共 7 個暫存器。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`spi_ctrl_inst`）
