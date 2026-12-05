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
