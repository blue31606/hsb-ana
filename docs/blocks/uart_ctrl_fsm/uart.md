# `uart`

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](README.md) › **`uart`**（`uart_core`）

原始碼：[`fpga/nv_hsb_ip/uart/uart.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv)（691 行）。分類：周邊介面。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![uart block view](uart.svg)](uart.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](uart-logic.md) | UART 收發核心。 |

## 說明

**傳送**（[uart.sv#L149–L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L149-L249)）：`baud_tick` 是自由運轉的分頻器（每 `baud_div + 1` 個時脈一次），TX 不重新對齊，所以 start bit 的起點會落在下一個 tick，最多晚 1/8 bit。每個 bit 持續 8 個 tick，LSB first；parity 在資料之後；stop bit 長度 8 / 12 / 16 tick（1 / 1.5 / 2 bit）。連續送出時 stop bit 剛好 8 tick，下一個 start bit 緊接著開始，沒有額外的 idle。`tx_en` 在一個 frame 中途清掉時狀態機凍結，TX 線停在當時的位準，可能一直是 0（break）。

**接收**（[uart.sv#L478–L644](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L478-L644)）：

| 項目 | 行為 | 原始碼 |
|---|---|---|
| 起始偵測 | 2 級同步後的下降緣；接收用獨立的 `rx_baud_counter`，在偵測到起始時設成 2 以補償同步器延遲 | [uart.sv#L277–L313](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L277-L313)、[uart.sv#L462–L475](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L462-L475) |
| 取樣點 | 沒有濾波時，在每個 bit 的第 4 個 tick（`OVERSAMPLE >> 1`）取樣，第 7 個 tick 決定。計數從起始後第一個 tick 算 0，所以實際取樣點約在 bit 的 5/8 處，不是正中間（R + M：逐拍模型 量到 start bit 的取樣點在線上邊緣之後 0.626 bit） | [uart.sv#L344–L349](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L344-L349) |
| 雜訊濾波 | 在中心 ± `glitch_window_width` 個 tick 內取樣並計數，依多數決門檻判斷；start bit 判為 1 或判斷不出來時設 glitch error，但**仍然把整個 frame 收完**再丟棄（`rx_discard_frame`），不會回到 IDLE 重新找起始 | [uart.sv#L351–L406](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L351-L406)、[uart.sv#L500–L526](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L500-L526) |
| stop bit 檢查 | 只在 `rx_oversample_cnt == 7` 檢查一次，用的是第 4 個 tick 的取樣值。設定 2 stop bit 時第二個 stop bit 不檢查 | [uart.sv#L609–L624](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L609-L624) |
| frame 結束 | 等完整的 stop bit 長度（`rx_stop_bit_cycles` 個 tick）才結束；最後那個 tick 剛好看到下降緣時直接進 `RX_START`，否則回 IDLE | [uart.sv#L625–L636](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L625-L636) |
| 輸出 | `rx_valid` 在 frame 結束時設定，直到 `rx_ready`；5–7 bit 時資料在 shift register 高位，輸出前右移對齊 | [uart.sv#L656–L688](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L656-L688) |
| loopback | `loopback_en` 時 RX 輸入直接接 `tx_reg` | [uart.sv#L459–L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L459-L460) |

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `OVERSAMPLE` | `8` | Changed from 16 to 8 for better baud rate accuracy |
| `DATA_WIDTH` | `8` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`uart_ctrl_fsm`](README.md) | [`uart_core`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L367) | `OVERSAMPLE = 8`、`DATA_WIDTH = 8` |

## 注意事項

### PE-3

**中**｜接收端等完整 stop bit 才結束，只有最後一個 tick 剛好看到下降緣才接著收；對方稍快且連續送出時漏掉下一個 start bit，之後錯位

- 觸發條件：對方鮑率比 HSB 快約 `10⁶ / (10 × 8 × (baud_div + 1))` ppm 以上（115.7 kbaud 時 116 ppm）、frame 間沒有 idle
- 確認方法：R + M
- 建議修正：見 F-9（見下方）
- 定向測試 U2 `tb_uart_rx_rate`（單元）：激勵：行為模型以 `+ERR_PPM` 偏差連續送 64 個 8N1 frame，frame 之間沒有 idle；判斷：64 個 byte 全部正確收到；在 `41cecaa` 上預期：`ERR_PPM` ≥ 116 失敗、≤ 100 通過（由 UART 模型 算出：門檻約為每個 frame 快 1 個時脈）

#### 修正草稿 F-9：UART stop bit

[uart.sv#L609–L636](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L609-L636)：在 stop bit 的取樣點（中間）就完成 frame 並回到 IDLE，讓下一個下降緣不論何時出現都能被 IDLE 接住；設定 2 stop bit 時在第二個 stop bit 中間再檢查一次。對應地，`rx_start_lock` 的第二個條件可以拿掉。

### PE-4

**低**｜取樣點約在 bit 的 5/8；2 stop bit 不檢查第二個；假 start bit 仍佔用一整個 frame

- 觸發條件：鮑率誤差大、雜訊
- 確認方法：R + M
- 建議修正：取樣點改在 `cnt == 3`；假 start 直接回 IDLE

### NT-9

**註**｜埠註解寫 16x oversampling，參數是 8

## 埠

<details><summary>25 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `baud_div` | 輸入 | `[15:0]` |
| `tx_en` | 輸入 | 1 |
| `rx_en` | 輸入 | 1 |
| `loopback_en` | 輸入 | 1 |
| `data_width` | 輸入 | `[3:0]` |
| `parity_mode` | 輸入 | `[1:0]` |
| `stop_bits_mode` | 輸入 | `[1:0]` |
| `tx_data` | 輸入 | `[DATA_WIDTH-1:0]` |
| `tx_valid` | 輸入 | 1 |
| `tx_ready` | 輸出 | 1 |
| `rx_data` | 輸出 | `[DATA_WIDTH-1:0]` |
| `rx_valid` | 輸出 | 1 |
| `rx_ready` | 輸入 | 1 |
| `rx_parity_error` | 輸出 | 1 |
| `rx_frame_error` | 輸出 | 1 |
| `uart_tx` | 輸出 | 1 |
| `uart_rx` | 輸入 | 1 |
| `rts_n` | 輸入 | 1 |
| `glitch_window_width` | 輸入 | `[3:0]` |
| `glitch_start_bit_majority` | 輸入 | `[3:0]` |
| `glitch_data_bit_majority` | 輸入 | `[3:0]` |
| `glitch_filter_en` | 輸入 | 1 |
| `glitch_error` | 輸出 | 1 |

</details>

## 被誰使用

- [`uart_ctrl_fsm`](README.md)：`uart_core`
