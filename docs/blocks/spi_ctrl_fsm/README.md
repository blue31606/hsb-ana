# `spi_ctrl_fsm`

位置：[`HOLOLINK_top`](../README.md) › **`spi_ctrl_fsm`**（`spi_ctrl_inst`）

原始碼：[`fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv)（342 行）。分類：周邊介面。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![spi_ctrl_fsm block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](spi_ctrl_fsm-logic.md) | SPI 交易層：把軟體寫在 data buffer 裡的一筆交易（命令長度、寫入長度、讀取長度、turnaround 長度）拆成一連串 by… |
| [暫存器](spi_ctrl_fsm-regs.md) | `u_reg_map` 的位址與用途；總表 7 個暫存器 |

## 說明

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
| 讀取段 | `num_rd_bytes` 個 byte；讀取計數在命令段就開始累加，所以讀回資料放在緩衝區 `num_cmd_bytes` 之後（R，見下方） |
| CS | 第一個 SCK 邊緣前固定等 2 個 SCK 週期（`spi.sv` 註解） |

時脈：`prescaler` 是每個 SCK 半週期的 APB 時脈數減 1，`f_SCK = f_APB / (2 × (prescaler + 1))`。`spi_mode = {CPHA, CPOL}`，CPOL 必須在新命令前至少一拍改好。

讀取段的資料位置已逐行確認（R）：命令段 `read = 1`，所以命令段期間 MISO 上的 byte 也會寫回緩衝區 byte `0 … num_cmd_bytes − 1`（蓋掉命令本身）；寫入段不擷取；讀取段的 byte 接著寫到 `num_cmd_bytes` 起的位置，也會蓋掉寫入段的資料。host 的 `spi_transaction()` 從 offset `num_cmd_bytes` 讀回結果，與此一致。

**APB 讀緩衝區要先清 start。** [spi_ctrl_fsm.sv#L154–L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L154-L172)：`o_busy || fsm_start` 時 RAM 位址由 SPI 引擎控制，APB 讀到的是引擎目前的位址，不是 `paddr`。host 程式在讀回資料前寫 `control = 0` 並註明「Data doesn't show up until we clear done」，原因就在這裡。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `NUM_INST` | `1` |  |
| `RAM_DEPTH` | `128` |  |

## 注意事項

### PE-1

**中**｜只讀不寫（`num_cmd = num_wr = 0`）的交易永遠不開始，`busy` 一直為 1，只能整體 reset

- 觸發條件：host `spi_transaction()` 傳空的命令與寫入
- 確認方法：R
- 建議修正：見 F-8（見下方）
- 定向測試 S2 `dt_spi_read_only`（系統）：激勵：`num_wr = 0`、`num_cmd = 0`、`num_rd = 4` 後 start；判斷：`status[4]` done、`status[0]` 不 busy；在 `41cecaa` 上預期：busy 一直為 1，失敗

#### 修正草稿 F-8：SPI 卡死

[spi_ctrl_fsm.sv#L256–L270](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L256-L270)：讓 `SPI_READ` 也能啟動引擎，並把沒有任何 byte 的交易直接結束。

```diff
-assign start      = ((state == SPI_CMD) || (state == SPI_WRITE));
+assign start      = ((state == SPI_CMD) || (state == SPI_WRITE) || (state == SPI_READ));
 ...
-          state_nxt = (num_cmd_bytes == 3'h0) ?
-                      (num_wr_bytes == '0)    ? SPI_READ  :
+          state_nxt = (num_cmd_bytes == 3'h0) ?
+                      (num_wr_bytes == '0)    ? ((num_rd_bytes == '0) ? SPI_DONE : SPI_READ) :
                                                 SPI_WRITE :
                                                  SPI_CMD  ;
```

`spi.sv` 的 `start` 註解要求「Must have write = 1 at the same time」，但 IDLE 分支其實已經處理 `write = 0`（`SDIO_en = 0`），所以讀取起頭應可運作，需模擬確認。`busy` 的設定條件也要涵蓋直接進 `SPI_DONE` 的情況。

[spi.sv#L295](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L295)：計數器加寬到能涵蓋 8-bit 的 `turnaround_len`。

```diff
-reg [5:0]                    rSentCnt;
+reg [8:0]                    rSentCnt;   // turnaround needs up to (255-1)*2 = 508
```

`rSentCntMax` 與其他比較也要跟著改成 9 bit。另一個做法是 TURNAROUND 用獨立的計數器。

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) |  | [L48](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L48-L53) |
| `data_buffer` | [`dp_ram`](../lib/dp_ram.md) |  | [L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L185-L190) |
| `spi` | [`spi`](spi.md) |  | [L222](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L222-L224) |

<details><summary>連線明細</summary>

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

## 埠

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

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`spi_ctrl_inst`
