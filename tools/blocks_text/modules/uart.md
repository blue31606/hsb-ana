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
