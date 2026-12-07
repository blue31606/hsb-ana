# `spi`

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](README.md) › **`spi`**（`spi`）

## 功能綜觀

**SPI 位元層引擎：一次處理一個 byte 命令，依除頻值產生 SCLK 與 CS，移出寫入資料、移入讀取資料，完成時回 `cmd_ack`。**

## 方塊圖

[![spi block view](spi.svg)](spi.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**SPI 位元組層控制器，支援 single / dual / quad（`spi_width` 0 / 1 / 2）與四種 SPI mode（CPOL / CPHA）。** IDLE 收到 `start` 時鎖存這個 byte 的命令（讀 / 寫 / 是否結束、寬度、分頻 `prescaler`），拉低選定目標的 `CS_N`，SCK 停在 CPOL 電位，並先把第一筆資料放上 SDIO。CS_SETUP 固定等兩個 SCK 週期才開始時脈。之後 SEND / WAIT 兩個狀態交替翻轉 SCK（每 `prescaler + 1` 拍一次）：SEND 邊緣上把寫入資料左移、讀取時從 SDIO 取樣進 `rRdData`（每次 1 / 2 / 4 bit）；WAIT 邊緣上送出下一段寫入資料。一個 byte（`rSentCnt` 到 8）結束時：若是結束命令就拉高 CS 回 IDLE；若要求 turnaround（例如讀取前的 dummy cycle），進 TURNAROUND 空轉 `turnaround_len` 個時脈並放開 SDIO；否則立即接著下一個 byte（`cmd_ack` 通知上層），CS 保持低。讀滿一個 byte 時拉 `rd_data_valid`。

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
| 命令暫存 | `rSpiCmd = {write, stop, read, CPHA, CPOL}`，在 IDLE 或前一個 byte 結束時鎖存；`prescaler`、`spi_width`、`turnaround_len` 也在這時鎖存 |  |
| CS setup | `CS_SETUP` 數 4 個半週期（2 個 SCK 週期）才出第一個邊緣 |  |
| 每拍位元數 | 單線 1、雙線 2、四線 4；`rd_data_valid` 在最後一次取樣時產生（`rSentCnt` = 7 / 6 / 4） |  |
| 取樣與驅動 | `SEND` 結束時取樣（單線用 `SDIO[1]` 當 MISO；雙線 `SDIO[1:0]`、四線 `SDIO[3:0]`，高位線在前），`WAIT` 結束時送出下一組位元；MSB first |  |
| IO 方向 | 單線寫入：`SDIO_en = 1101`，`SDIO[0]` = MOSI，`SDIO[2]` / `SDIO[3]` 固定驅動 1（WP# / HOLD#）；雙線、四線寫入：四條都驅動，雙線時 `SDIO[3:2] = 11`；**讀取時四條都放開**，單線讀取期間 WP# / HOLD# 也不再驅動 |  |
| 連續 byte | 沒有 stop 也沒有 turnaround 時，在第 8 bit 後的同一個邊緣直接接受下一個 byte，byte 之間沒有空檔；`spi_ctrl_fsm` 一定要在這時提供命令 |  |
| 結束 | 第 8 bit 後 `stop` 為 1：放開 CS 回 IDLE。CPHA = 0 時最後一個邊緣（SCK 回到 CPOL）發生在 IDLE，比 CS 拉高晚 1 個 APB 時脈 |  |
| turnaround | 進入時翻轉一次，之後每個半週期翻轉，直到 `rSentCnt == (turnaround_len − 1) × 2`，共 `turnaround_len` 個 SCK 週期；資料線放開 |  |
| 目標選擇 | `targ_sel ≥ NUM_TARGETS` 時沒有 CS 被拉低，但交易照常進行；HSB 固定 `targ_sel = 0`、`NUM_TARGETS = 1`，多組匯流排靠 `bus_en` 選 |  |

## 相關

被誰使用：[`spi_ctrl_fsm`](README.md)（`spi`）
