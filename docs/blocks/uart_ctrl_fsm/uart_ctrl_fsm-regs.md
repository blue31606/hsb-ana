# `uart_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](README.md) › **暫存器**

[![暫存器](uart_ctrl_fsm-regs.svg)](uart_ctrl_fsm-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L70](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L70)。參數：`N_CTRL = 5`、`N_STAT = 2`、`W_OFST = 8`、`SAME_CLK = 1`。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x00` | 控制（RW） | `ctrl_reg[0]` | [L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L118) `assign uart_enable = ctrl_reg[0][0] #124; uart_enable_override;`<br/>[L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L119) `assign tx_enable = ctrl_reg[0][1] #124; uart_enable_override;`<br/>[L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L120) `assign rx_enable = ctrl_reg[0][2] #124; uart_enable_override;` |
| `0x04` | 控制（RW） | `ctrl_reg[1]` | [L125](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L125) `assign baud_div = ctrl_reg[1][15:0];`<br/>[L152](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L152) `assign tx_afull_reg = ctrl_reg[1][23:16];`<br/>[L153](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L153) `assign tx_aempty_reg = ctrl_reg[1][31:24];` |
| `0x08` | 控制（RW） | `ctrl_reg[2]` | [L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L200) `assign tx_empty_int_en = ctrl_reg[2][0];`<br/>[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L201) `assign tx_afull_int_en = ctrl_reg[2][1];`<br/>[L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L202) `assign tx_aempty_int_en = ctrl_reg[2][2];` |
| `0x0C` | 控制（RW） | `ctrl_reg[3]` | [L430](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L430) `assign clear_tx_fifo_empty_sticky = ctrl_reg[3][0];`<br/>[L431](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L431) `assign clear_tx_fifo_afull_sticky = ctrl_reg[3][1];`<br/>[L432](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L432) `assign clear_tx_fifo_aempty_sticky = ctrl_reg[3][2];` |
| `0x10` | 控制（RW） | `ctrl_reg[4]` | [L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L213) `assign glitch_window_width = ctrl_reg[4][3:0];`<br/>[L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L214) `assign glitch_start_bit_majority = ctrl_reg[4][7:4];`<br/>[L215](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L215) `assign glitch_data_bit_majority = ctrl_reg[4][11:8];` |
| `0x80` | 狀態（RO） | `stat_reg[0]` | [L220](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L220) `assign stat_reg[0][0] = uart_tx_busy;`<br/>[L221](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L221) `assign stat_reg[0][1] = uart_rx_busy;`<br/>[L222](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L222) `assign stat_reg[0][2] = tx_fifo_full;` |
| `0x84` | 狀態（RO） | `stat_reg[1]` | [L236](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L236) `assign stat_reg[1][0] = tx_empty_int_status;`<br/>[L237](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L237) `assign stat_reg[1][1] = tx_afull_int_status;`<br/>[L238](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L238) `assign stat_reg[1][2] = tx_aempty_int_status;` |

`N_CTRL` = 5（RTL 用到 5 個）、`N_STAT` = 2（RTL 用到 2 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0400` | [UART](../uart_ctrl_fsm/README.md#uart) | `uart_ctrl_fsm` | - | 10 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0300_0400` | `ctrl` | RW | `0x00000000` | [UART](../uart_ctrl_fsm/README.md#uart) | 啟用、TX / RX、loopback、資料位元、parity、FIFO reset、stop bit |
| `0x0300_0404` | `baud / thresh` | RW | `0x00000000` | [UART](../uart_ctrl_fsm/README.md#uart) | [15:0] 鮑率除數、[23:16] / [31:24] TX FIFO 門檻 |
| `0x0300_0408` | `int_en` | RW | `0x00000000` | [UART](../uart_ctrl_fsm/README.md#uart) |  |
| `0x0300_040C` | `int_clr` | RW | `0x00000000` | [UART](../uart_ctrl_fsm/README.md#uart) |  |
| `0x0300_0410` | `glitch` | RW | `0x00000000` | [UART](../uart_ctrl_fsm/README.md#uart) | [3:0] 視窗寬度、[7:4] / [11:8] start / data 多數決門檻、[16] 濾波啟用 |
| `0x0300_0480` | `status` | RO |  | [UART](../uart_ctrl_fsm/README.md#uart) |  |
| `0x0300_0484` | `int_status` | RO |  | [UART](../uart_ctrl_fsm/README.md#uart) |  |
| `0x0300_0540` | `tx_data` | W |  | [UART](../uart_ctrl_fsm/README.md#uart) | 讀回：TX FIFO 滿時 0xFF |
| `0x0300_0544` | `rx_data` | RO |  | [UART](../uart_ctrl_fsm/README.md#uart) | 讀取時彈出 RX FIFO |
| `0x0300_0548` | `last_rx` | RO |  | [UART](../uart_ctrl_fsm/README.md#uart) | 最後收到的 byte（`ctrl[10]` 清除） |
