# 周邊控制器總覽

[← top view](../README.md)

三個周邊控制器都掛在 APB 周邊區（`0x0300_0000`），在 APB 時脈下運作，結構相同：

- 控制 / 狀態暫存器（APB 位址 bit 8 = 0）
- 資料緩衝 RAM（APB 位址 bit 8 = 1，offset 0x100 起）
- 一個協定引擎
- 多組實體匯流排共用一個控制器，用 `bus_en` 選擇目前驅動哪一組

| 控制器 | 原始碼 | 行數 | 基底 | 實例 |
|---|---|---|---|---|
| I2C | [`i2c/i2c_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv)、`i2c.sv` | 378 + 304 | `0x0300_0200` | [`HOLOLINK_top.sv#L1105`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1105) |
| SPI / QSPI | [`spi/spi_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv)、`spi.sv` | 341 + 324 | `0x0300_0000` | [L1055](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1055) |
| UART | [`uart/uart_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv)、`uart.sv` | 628 + 690 | `0x0300_0400` | [L1137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1137) |
| GPIO | [`glb_ctrl/glb_ctrl_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv) | 131 | `0x0000_0000` | [L776](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L776) |

分析深度：I2C、SPI、UART 的控制器與位元引擎都逐行讀過。

## 注意事項

1. I2C 的 10-bit 位址讀取不符合 I2C 規格：repeated start 後送出 `11110xx1`，接著又**寫出**一次低 8 bit 位址（`I2C_RS_DEV_ADDR` 狀態一律是寫入），規格中這時應該開始讀資料（R + I：只依程式推論，未對照實際裝置）。（[PE-6](../system/issues.md)）
2. I2C `status[2]` 名為 arbitration lost，實際是 SCL / SDA 逾時。（[NT-8](../system/issues.md)）
   `status[1]` 固定為 0，host 的 `I2C_FSM_ERR` 檢查因此不會成立（[NT-15](../system/issues.md)）。
3. host 固定寫 `clk_cnt = 0x19`。APB 時脈較高的板級（PYNQ 50 MHz、Terasic S10 100 MHz）上 SCL 會是約 1 MHz、2 MHz，超過 Fast-mode 400 kHz（R + X：host 的 `set_i2c_clock()` 不分板級寫 `0x19`，[hololink.cpp#L2586–L2591](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/src/hololink/core/hololink.cpp#L2586-L2591)）。（[PE-5](../system/issues.md)）
4. I2C 讀回資料覆蓋緩衝區開頭的寫入資料，連續使用時要重新寫入。
5. **SPI 只讀不寫的交易會卡死。** `num_cmd_bytes = 0` 且 `num_wr_bytes = 0` 時 `spi_ctrl_fsm` 直接進 `SPI_READ`，但 `start` 只在 `SPI_CMD` / `SPI_WRITE` 狀態送出（[spi_ctrl_fsm.sv#L256–L259](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L256-L259)），引擎永遠不開始，`ack_rise` 不會發生，狀態停在 `SPI_READ`、`busy` 一直為 1。三個長度都是 0 時也一樣。沒有軟體 reset SPI 的方法（host 註解「Hololink FPGA doesn't support resetting the SPI interface」）。host `spi_transaction()` 不擋這種參數（R）。（[PE-1](../system/issues.md)）
6. **SPI `turnaround_len` > 32 會卡死。** 結束條件 `rSentCnt == (rTurnaroundLen − 1) × 2` 中的常數是 32-bit，比較在 32 bit 下進行，而 `rSentCnt` 只有 6 bit（最大 63）。`turnaround_len` ≥ 33 時右邊 ≥ 64，永遠不相等，SCK 一直翻轉、CS 一直拉低（[spi.sv#L295](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L295)）。暫存器有 8 bit，host 只檢查 `< 256`（R）。（[PE-2](../system/issues.md)）
7. **UART 接收端在連續資料下可能失去同步。** frame 要等完整的 stop bit 才結束，只有在最後一個 tick 剛好看到下降緣才會接著收下一個 frame（[uart.sv#L282–L283](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L282-L283)、[uart.sv#L625–L636](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L625-L636)）。對方的鮑率只要比 HSB 稍快、而且 frame 之間沒有 idle，下一個 start bit 的下降緣就會落在 stop bit 期間而被忽略；回到 IDLE 時線上已經是 start bit，要等到資料位元中下一個 1 → 0 才會「起始」，之後的 byte 都錯位。一般 UART 在 stop bit 中間就回到 idle 以容忍這個誤差。以 逐拍模型 重現（R + M）：`baud_div = 107`（100 MHz 時約 115.7 kbaud）、64 個背靠背 8N1 frame，對方慢 0–2 % 時全部正確；對方快 116 ppm 以上時只收到 48 個、依序正確的只有 1 個。門檻大約是「每個 frame 快 1 個 HSB 時脈」，也就是 `10⁶ / (10 × 8 × (baud_div + 1))` ppm（`baud_div` = 15、53、107 時分別量到 795、235、116 ppm）。一般晶振的誤差就在這個範圍內，鮑率越低越容易發生。（[PE-3](../system/issues.md)）
8. UART 2 stop bit 模式不檢查第二個 stop bit；start bit 判為雜訊時仍佔用一整個 frame 的時間。（[PE-4](../system/issues.md)）
9. **I2C 與 SPI 控制器的輸入沒有同步器。** `i2c.sv` 直接在 APB 時脈取樣 `scl_i` / `sda_i`（例如 [L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L117)、[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L187)），SPI 的 `SDIO_in` 也一樣；UART 則有兩級 `rx_sync`（[uart.sv#L464–L469](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L464-L469)）。同步交給板級，而板級的做法不一致：CPNX100 與 NV MIPI 在 `hif_clk` 上做 `glitch_filter` / `data_sync`，再送進 APB 時脈的控制器（兩個時脈不同）；MPF200 直接接 I/O buffer；只有 S10 的濾波器時脈就是 APB 時脈（R，`tools/scan_cdc_ports.py`）。後果是 APB 端用一級正反器取樣非同步變化的訊號，有亞穩態的機率；I2C / SPI 的訊號變化慢、取樣時多半已穩定，實際影響小（I）（[PE-17](../system/issues.md)）。
