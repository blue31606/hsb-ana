# `spi_ctrl_fsm`

位置：[`HOLOLINK_top`](../README.md) › **`spi_ctrl_fsm`**（`spi_ctrl_inst`）

## 功能綜觀

SPI 主控制器（定義 `SPI_INST` 時存在）。軟體在資料緩衝寫好一筆交易（命令、寫入、讀取、turnaround 長度）後啟動，本模組把交易拆成一連串 byte 命令交給 `spi` 位元層執行，讀回的資料寫回緩衝；完成時送出事件。

原始碼：[`fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv)（342 行）。分類：周邊介面。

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
| 本層邏輯「本層邏輯」 | — | SPI 交易層：把軟體寫在 data buffer 裡的一筆交易（命令長度、寫入長度、讀取長度、turnaround 長度）拆成一連串 by… |

### `u_reg_map`（s_apb_reg）

SPI 控制器的 APB 暫存器：除頻值、命令長度、致能等設定，以及忙碌 / 完成狀態。

- 輸入來自：埠 `APB`（APB）；`spi`（stat_reg）
- 輸出送往：本模組的輸出埠（o_bus_en）；`spi`（prescaler 等 4 條）
- 參數：`N_CTRL = 5`、`N_STAT = 1`、`W_OFST = w_ofst`、`SAME_CLK = 1`
- 原始碼：[L48](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L48-L53)

### `data_buffer`（dp_ram）

資料緩衝 RAM：APB 寫入要送出的資料，SPI 讀回的資料也寫回這裡供 APB 讀取。

- 輸入來自：本層邏輯「本層邏輯」（db_addr 等 3 條）
- 輸出送往：`spi`（spi_db_data）
- 參數：`DATA_WIDTH = 32`、`RAM_TYPE = "SIMPLE"`、`MEM_STYLE = "BLOCK"`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L185-L190)

### `spi`（spi）

SPI 位元層：依設定產生 CS、SCLK，逐位元移出 / 移入 SDIO 資料。

- 輸入來自：本模組的輸入埠（SDIO_in）；`u_reg_map`（prescaler 等 4 條）；`data_buffer`（spi_db_data）；本層邏輯「本層邏輯」（read 等 5 條）
- 輸出送往：本模組的輸出埠（CS_N 等 4 條）；本層邏輯「本層邏輯」（cmd_ack 等 3 條）；`u_reg_map`（stat_reg）
- 參數：`NUM_TARGETS = 1`
- 原始碼：[L222](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L222-L224)

### 本層邏輯「本層邏輯」

SPI 交易層：把軟體寫在 data buffer 裡的一筆交易（命令長度、寫入長度、讀取長度、turnaround 長度）拆成一連串 byte 命令交給 `spi`。`fsm_start` 時若設定合法就開始（`busy`，同時放在狀態暫存器 bit 0），否則設 `cmd_err`。狀態依序 SPI_CMD（送命令 / 位址 byte）→ SPI_WRITE（寫入資料 byte）→ SPI_TURN（需要時插入 turnaround）→ SPI_READ（讀取 byte）→ SPI_DONE，每個 byte 完成（`cmd_ack` 上升）才前進，`transaction_cnt` 計數已送的 byte，最後一個 byte 拉 `stop` 讓 CS 拉高。讀到的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`），交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 存取。

- 輸入來自：`spi`（cmd_ack 等 3 條）
- 輸出送往：`data_buffer`（db_addr 等 3 條）；本模組的輸出埠（o_busy）；`spi`（read 等 5 條）
- 詳細說明：[本層邏輯](spi_ctrl_fsm-logic.md)

## 運作細節

### SPI / QSPI

| Offset | 位元 | 說明 |
|---|---|---|
| 0x00 | `[0]` | start |
| 0x04 | | `bus_en` |
| 0x08 | `[15:0]` / `[31:16]` | 寫入 / 讀取 byte 數 |
| 0x0C | `[3:0]` | prescaler |
| | `[5:4]` | SPI mode（CPOL / CPHA） |
| | `[9:8]` | 資料線寬度（1 / 2 / 4 線，只在資料階段） |
| 0x10 | `[7:0]` | turnaround 拍數 |
| | `[15:8]` | 命令 byte 數（命令階段固定單線） |
| 0x80 | `[0]` busy、`[1]` 命令錯誤、`[4]` done | 狀態 |
| 0x100– | | 資料緩衝 |

交易分三段：命令（`num_cmd_bytes`）→ turnaround → 資料（寫或讀）。`num_wr_bytes < num_cmd_bytes` 時回報命令錯誤。

#### SPI 交易狀態機（`spi_ctrl_fsm`）

[spi_ctrl_fsm.sv#L261–L341](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L261-L341)：`IDLE → CMD → WRITE → TURN → READ → DONE`，各段長度為 0 時跳過。

| 項目 | 行為 |
|---|---|
| 命令段 | `num_cmd_bytes` 個 byte，固定單線；命令 byte 也算在 `num_wr_bytes` 內（`num_wr_bytes ≥ num_cmd_bytes`，否則 `status[1]`） |
| 寫入段 | 剩下的 `num_wr_bytes − num_cmd_bytes` 個 byte，線寬依 `0x0C[9:8]` |
| turnaround | `0x10[7:0]` 個時脈，用於 QSPI flash 的 dummy cycle |
| 讀取段 | `num_rd_bytes` 個 byte；讀取計數在命令段就開始累加，所以讀回資料放在緩衝區 `num_cmd_bytes` 之後 |
| CS | 第一個 SCK 邊緣前固定等 2 個 SCK 週期（`spi.sv` 註解） |

時脈：`prescaler` 是每個 SCK 半週期的 APB 時脈數減 1，`f_SCK = f_APB / (2 × (prescaler + 1))`。`spi_mode = {CPHA, CPOL}`。

命令段 `read = 1`，所以命令段期間 MISO 上的 byte 也會寫回緩衝區 byte `0 … num_cmd_bytes − 1`（蓋掉命令本身）；寫入段不擷取；讀取段的 byte 接著寫到 `num_cmd_bytes` 起的位置，也會蓋掉寫入段的資料。host 的 `spi_transaction()` 從 offset `num_cmd_bytes` 讀回結果，與此一致。

**APB 讀緩衝區要先清 start。** [spi_ctrl_fsm.sv#L154–L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L154-L172)：`o_busy || fsm_start` 時 RAM 位址由 SPI 引擎控制，APB 讀到的是引擎目前的位址，不是 `paddr`。host 程式在讀回資料前寫 `control = 0` 並註明「Data doesn't show up until we clear done」，原因就在這裡。

## 暫存器

[暫存器位址與欄位](spi_ctrl_fsm-regs.md)：`u_reg_map`，共 7 個暫存器。

## 參考

<details markdown="1"><summary>參數（2）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `NUM_INST` | `1` |  |
| `RAM_DEPTH` | `128` |  |

</details>

<details markdown="1"><summary>連線明細（11）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `spi` | `其他（輸出）` | CS_N 等 4 條 | `CS_N`、`SCK`、`SDIO_en`、`SDIO_out` |
| `其他（輸入）` | `spi` | SDIO_in | `SDIO_in` |
| `spi` | `本層邏輯` | cmd_ack 等 3 條 | `cmd_ack`、`rd_data`、`rd_data_valid` |
| `u_reg_map` | `其他（輸出）` | o_bus_en | `o_bus_en` |
| `u_reg_map` | `spi` | prescaler 等 4 條 | `prescaler`、`spi_mode`、`spi_width`、`turnaround_len` |
| `data_buffer` | `spi` | spi_db_data | `spi_db_data` |
| `APB（輸入）` | `u_reg_map` | APB | `ctrl_apb_m2s` |
| `spi` | `u_reg_map` | stat_reg | `stat_reg` |
| `本層邏輯` | `data_buffer` | db_addr 等 3 條 | `db_addr`、`db_wr_data`、`db_wr_en` |
| `本層邏輯` | `其他（輸出）` | o_busy | `o_busy` |
| `本層邏輯` | `spi` | read 等 5 條 | `read`、`start`、`stop`、`turnaround`、`write` |

</details>

<details markdown="1"><summary>埠（11）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `o_busy` | 輸出 | 1 |
| `o_bus_en` | 輸出 | `[$clog2(NUM_INST)-1:0]` |
| `CS_N` | 輸出 | 1 |
| `SCK` | 輸出 | 1 |
| `SDIO_en` | 輸出 | `[3:0]` |
| `SDIO_in` | 輸入 | `[3:0]` |
| `SDIO_out` | 輸出 | `[3:0]` |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`spi_ctrl_inst`）
