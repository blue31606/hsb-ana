# `spi`

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](README.md) › **`spi`**（`spi`）

原始碼：[`fpga/nv_hsb_ip/spi/spi.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv)（325 行）。分類：周邊介面。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![spi block view](spi.svg)](spi.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](spi-logic.md) | SPI 位元組層控制器，支援 single / dual / quad（`spi_width` 0 / 1 / 2）與四種 SPI mode… |

## 說明

[spi.sv#L135–L310](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L135-L310)。引擎一次處理 1 byte，`spi_ctrl_fsm` 在每個 `cmd_ack` 上升時給下一個 byte 的命令。

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> CS_SETUP: start（拉低 CS）
    CS_SETUP --> SEND: 4 個半週期後，CPHA=0
    CS_SETUP --> WAIT: 4 個半週期後，CPHA=1
    SEND --> WAIT: 半週期結束，SCK 翻轉，取樣 MISO
    WAIT --> SEND: 還沒滿 8 bit，SCK 翻轉，送出下一 bit
    WAIT --> IDLE: 滿 8 bit 且 stop（放開 CS）
    WAIT --> TURNAROUND: 滿 8 bit 且 turnaround
    WAIT --> SEND: 滿 8 bit，接受下一個 byte（不間斷）
    TURNAROUND --> WAIT: 2 × turnaround_len 個邊緣後
```

| 項目 | 行為 | 原始碼 |
|---|---|---|
| 命令暫存 | `rSpiCmd = {write, stop, read, CPHA, CPOL}`，在 IDLE 或前一個 byte 結束時鎖存；`prescaler`、`spi_width`、`turnaround_len` 也在這時鎖存 | [spi.sv#L156–L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L156-L165) |
| CS setup | `CS_SETUP` 數 4 個半週期（2 個 SCK 週期）才出第一個邊緣 | [spi.sv#L191–L208](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L191-L208) |
| 每拍位元數 | 單線 1、雙線 2、四線 4；`rd_data_valid` 在最後一次取樣時產生（`rSentCnt` = 7 / 6 / 4） | [spi.sv#L114–L133](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L114-L133) |
| 取樣與驅動 | `SEND` 結束時取樣（單線用 `SDIO[1]` 當 MISO；雙線 `SDIO[1:0]`、四線 `SDIO[3:0]`，高位線在前），`WAIT` 結束時送出下一組位元；MSB first | [spi.sv#L210–L252](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L210-L252) |
| IO 方向 | 單線寫入：`SDIO_en = 1101`，`SDIO[0]` = MOSI，`SDIO[2]` / `SDIO[3]` 固定驅動 1（WP# / HOLD#）；雙線、四線寫入：四條都驅動，雙線時 `SDIO[3:2] = 11`；**讀取時四條都放開**，單線讀取期間 WP# / HOLD# 也不再驅動 | [spi.sv#L100–L112](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L100-L112)、[spi.sv#L176–L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L176-L179) |
| 連續 byte | 沒有 stop 也沒有 turnaround 時，在第 8 bit 後的同一個邊緣直接接受下一個 byte，byte 之間沒有空檔；`spi_ctrl_fsm` 一定要在這時提供命令 | [spi.sv#L268–L283](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L268-L283) |
| 結束 | 第 8 bit 後 `stop` 為 1：放開 CS 回 IDLE。CPHA = 0 時最後一個邊緣（SCK 回到 CPOL）發生在 IDLE，比 CS 拉高晚 1 個 APB 時脈 | [spi.sv#L253–L258](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L253-L258) |
| turnaround | 進入時翻轉一次，之後每個半週期翻轉，直到 `rSentCnt == (turnaround_len − 1) × 2`，共 `turnaround_len` 個 SCK 週期；資料線放開 | [spi.sv#L289–L307](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L289-L307) |
| 目標選擇 | `targ_sel ≥ NUM_TARGETS` 時沒有 CS 被拉低，但交易照常進行；HSB 固定 `targ_sel = 0`、`NUM_TARGETS = 1`，多組匯流排靠 `bus_en` 選 | [spi.sv#L170–L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L170-L172) |

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `NUM_TARGETS` | `1` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`spi_ctrl_fsm`](README.md) | [`spi`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L224) | `NUM_TARGETS = 1` |

## 注意事項

### PE-2

**中**｜`turnaround_len ≥ 33` 時 TURNAROUND 永不結束

- 觸發條件：設定大的 dummy cycle（host 允許到 255）
- 確認方法：R
- 建議修正：見 F-8（見下方）
- 定向測試 U1 `tb_spi_turnaround`（單元）：激勵：1 個命令 byte + turnaround `LEN` = 1、2、8、31、32、33、40、255；判斷：`busy` 在合理時間內清除，turnaround 期間 SCK 邊緣數 = 2 × `LEN`；在 `41cecaa` 上預期：`LEN` ≥ 33 失敗
- 定向測試 S3 `dt_spi_long_turnaround`（系統）：激勵：1 個命令 byte、turnaround 32 / 33 / 40、讀 1 byte；判斷：交易完成；在 `41cecaa` 上預期：33、40 失敗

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

## 埠

<details><summary>22 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `prescaler` | 輸入 | `[3:0]` |
| `spi_mode` | 輸入 | `[1:0]` |
| `targ_sel` | 輸入 | `[2:0]` |
| `start` | 輸入 | 1 |
| `write` | 輸入 | 1 |
| `turnaround` | 輸入 | 1 |
| `read` | 輸入 | 1 |
| `stop` | 輸入 | 1 |
| `spi_width` | 輸入 | `[1:0]` |
| `turnaround_len` | 輸入 | `[7:0]` |
| `wr_data` | 輸入 | `[7:0]` |
| `cmd_ack` | 輸出 | 1 |
| `rd_data` | 輸出 | `[7:0]` |
| `rd_data_valid` | 輸出 | 1 |
| `busy` | 輸出 | 1 |
| `CS_N` | 輸出 | `[MAX_TARGET:0]` |
| `SCK` | 輸出 | 1 |
| `SDIO_en` | 輸出 | `[3:0]` |
| `SDIO_in` | 輸入 | `[3:0]` |
| `SDIO_out` | 輸出 | `[3:0]` |

</details>

## 被誰使用

- [`spi_ctrl_fsm`](README.md)：`spi`
