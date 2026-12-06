# `uart_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](README.md) › **暫存器**

## 概要

`uart_ctrl_fsm` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x03000400`（UART）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](uart_ctrl_fsm-regs.svg)](uart_ctrl_fsm-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

[原始碼 L70](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L70)。參數：`N_CTRL = 5`、`N_STAT = 2`、`W_OFST = 8`、`SAME_CLK = 1`。

**位址對照表**：基底 `0x03000400`（UART）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x03000400` | `0x00` | `ctrl` | RW | `0x00000000` | [0] | `ctrl_reg[0]` → [`uart_enable`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L118) | 啟用、TX / RX、loopback、資料位元、parity、FIFO reset、stop bit |
|  |  |  |  |  | [1] | `ctrl_reg[0]` → [`tx_enable`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L119) |  |
|  |  |  |  |  | [2] | `ctrl_reg[0]` → [`rx_enable`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L120) |  |
| `0x03000404` | `0x04` | `baud / thresh` | RW | `0x00000000` | [15:0] | `ctrl_reg[1]` → [`baud_div`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L125) | [15:0] 鮑率除數、[23:16] / [31:24] TX FIFO 門檻 |
|  |  |  |  |  | [23:16] | `ctrl_reg[1]` → [`tx_afull_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L152) |  |
|  |  |  |  |  | [31:24] | `ctrl_reg[1]` → [`tx_aempty_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L153) |  |
| `0x03000408` | `0x08` | `int_en` | RW | `0x00000000` | [0] | `ctrl_reg[2]` → [`tx_empty_int_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L200) |  |
|  |  |  |  |  | [1] | `ctrl_reg[2]` → [`tx_afull_int_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L201) |  |
|  |  |  |  |  | [2] | `ctrl_reg[2]` → [`tx_aempty_int_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L202) |  |
| `0x0300040C` | `0x0C` | `int_clr` | RW | `0x00000000` | [0] | `ctrl_reg[3]` → [`clear_tx_fifo_empty_sticky`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L430) |  |
|  |  |  |  |  | [1] | `ctrl_reg[3]` → [`clear_tx_fifo_afull_sticky`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L431) |  |
|  |  |  |  |  | [2] | `ctrl_reg[3]` → [`clear_tx_fifo_aempty_sticky`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L432) |  |
| `0x03000410` | `0x10` | `glitch` | RW | `0x00000000` | [3:0] | `ctrl_reg[4]` → [`glitch_window_width`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L213) | [3:0] 視窗寬度、[7:4] / [11:8] start / data 多數決門檻、[16] 濾波啟用 |
|  |  |  |  |  | [7:4] | `ctrl_reg[4]` → [`glitch_start_bit_majority`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L214) |  |
|  |  |  |  |  | [11:8] | `ctrl_reg[4]` → [`glitch_data_bit_majority`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L215) |  |
| `0x03000480` | `0x80` | `status` | RO |  | [0] | `stat_reg[0]` ← [`uart_tx_busy`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L220) |  |
|  |  |  |  |  | [1] | `stat_reg[0]` ← [`uart_rx_busy`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L221) |  |
|  |  |  |  |  | [2] | `stat_reg[0]` ← [`tx_fifo_full`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L222) |  |
| `0x03000484` | `0x84` | `int_status` | RO |  | [0] | `stat_reg[1]` ← [`tx_empty_int_status`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L236) |  |
|  |  |  |  |  | [1] | `stat_reg[1]` ← [`tx_afull_int_status`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L237) |  |
|  |  |  |  |  | [2] | `stat_reg[1]` ← [`tx_aempty_int_status`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L238) |  |
| `0x03000540` | `0x140` | `tx_data` | W |  |  | （RTL 沒有用到） | 讀回：TX FIFO 滿時 0xFF |
| `0x03000544` | `0x144` | `rx_data` | RO |  |  | （RTL 沒有用到） | 讀取時彈出 RX FIFO |
| `0x03000548` | `0x148` | `last_rx` | RO |  |  | （RTL 沒有用到） | 最後收到的 byte（`ctrl[10]` 清除） |

`N_CTRL` = 5（RTL 用到 5 個）、`N_STAT` = 2（RTL 用到 2 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0400` | [UART](../uart_ctrl_fsm/README.md) | `uart_ctrl_fsm` | - | 10 |
