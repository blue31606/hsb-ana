# `uart_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](README.md) › **暫存器**

APB 位址與欄位，取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

## 區塊

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0400` | [UART](../uart_ctrl_fsm/README.md#uart) | `uart_ctrl_fsm` | - | 10 |

## 暫存器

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
