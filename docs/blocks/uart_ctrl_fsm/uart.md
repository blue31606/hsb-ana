# `uart`

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](README.md) › **`uart`**（`uart_core`）

## 功能綜觀

UART 位元層：依鮑率除數收送起始位元、資料、同位與停止位元，偵測 frame / 同位錯誤與雜訊，支援 CTS / RTS 流量控制。

原始碼：[`fpga/nv_hsb_ip/uart/uart.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv)（691 行）。分類：控制・暫存器・周邊。

## 方塊圖

[![uart block view](uart.svg)](uart.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 內部運作

UART 收發核心。鮑率：`baud_counter` 每 `baud_div + 1` 拍產生一個 `baud_tick`，每個位元佔 `OVERSAMPLE` 個 tick（過取樣）。發送（`tx_en`）：TX_IDLE 線路保持 1；有資料（`tx_valid`）時依 `data_width`（5–8 bit）截取資料、算好同位元（`parity_mode`：無 / 奇 / 偶）與停止位長度，依序送 TX_START（0）→ TX_DATA（LSB 先送）→ TX_PARITY（有啟用才送）→ TX_STOP（1，長度依 `stop_bits_mode`）。接收有自己的鮑率計數器：偵測到起始位的下降沿就把計數器對齊（預設 2，補償兩級同步延遲），之後在每個位元中間取樣（可選 glitch filter：在一個視窗內多數決），檢查同位元與停止位，結果輸出 `rx_data` / `rx_valid` 以及 `rx_parity_error`、`rx_frame_error`、`glitch_error`。`loopback_en` 時 TX 直接接回 RX 供自我測試，`rts_n` / `cts` 提供硬體流量控制。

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

## 參考

<details markdown="1"><summary>參數（2）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `OVERSAMPLE` | `8` | Changed from 16 to 8 for better baud rate accuracy |
| `DATA_WIDTH` | `8` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`uart_ctrl_fsm`](README.md) | [`uart_core`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L367) | `OVERSAMPLE = 8`、`DATA_WIDTH = 8` |

</details>

<details markdown="1"><summary>埠（25）</summary>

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

被誰使用：[`uart_ctrl_fsm`](README.md)（`uart_core`）
