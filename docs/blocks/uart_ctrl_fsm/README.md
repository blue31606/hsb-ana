# `uart_ctrl_fsm`

位置：[`HOLOLINK_top`](../README.md) › **`uart_ctrl_fsm`**（`uart_ctrl_inst`）

## 功能綜觀

UART 控制器（定義 `UART_INST` 時存在）。APB 暫存器設定鮑率與格式，送出 / 接收資料經 FIFO 緩衝，`uart` 核心負責位元層收發；錯誤與 FIFO 狀態可產生中斷。

## 方塊圖

[![uart_ctrl_fsm block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | UART 的 APB 暫存器：鮑率除數、資料位元數、同位、停止位元、流量控制、中斷致能等設定，以及 FIFO 與錯誤狀態。 |
| `tx_fifo` | [`sc_fifo`](../lib/sc_fifo.md) | 送出 FIFO：APB 寫入的資料依序存入，`uart_core` 每送完一個字元讀出下一個。 |
| `rx_fifo` | [`sc_fifo`](../lib/sc_fifo.md) | 接收 FIFO：`uart_core` 收到的字元寫入，APB 讀取時讀出。 |
| `uart_core` | [`uart`](uart.md) | UART 位元層：依鮑率除數產生取樣時序，送出 / 接收起始位元、資料、同位與停止位元，並偵測 frame / 同位錯誤與雜訊。 |
| `uart_int_pulse_gen` | [`edge_to_pulse`](../lib/edge_to_pulse.md) | 把各中斷狀態（接收非空、錯誤等）的上升沿轉成脈衝，合成 `uart_interrupt` 輸出。 |
| 本層邏輯：本層邏輯 | — | UART 的暫存器介面與 FIFO 管理。 |

### `u_reg_map`（s_apb_reg）

UART 的 APB 暫存器：鮑率除數、資料位元數、同位、停止位元、流量控制、中斷致能等設定，以及 FIFO 與錯誤狀態。

### `tx_fifo`（sc_fifo）

送出 FIFO：APB 寫入的資料依序存入，`uart_core` 每送完一個字元讀出下一個。

### `rx_fifo`（sc_fifo）

接收 FIFO：`uart_core` 收到的字元寫入，APB 讀取時讀出。

### `uart_core`（uart）

UART 位元層：依鮑率除數產生取樣時序，送出 / 接收起始位元、資料、同位與停止位元，並偵測 frame / 同位錯誤與雜訊。

### `uart_int_pulse_gen`（edge_to_pulse）

把各中斷狀態（接收非空、錯誤等）的上升沿轉成脈衝，合成 `uart_interrupt` 輸出。

### 本層邏輯：本層邏輯

UART 的暫存器介面與 FIFO 管理。資料寬度設定 `data_width_sel`（00 / 01 / 10 / 11）轉成實際位元數 8 / 7 / 6 / 5 給核心。資料暫存器（APB 位址 0x40 / 0x44 / 0x48）：寫 0x40 把一個 byte 推進 TX FIFO（讀它可知 TX FIFO 是否滿）；讀 0x44 從 RX FIFO 取出一個 byte（FIFO 空時不取）；讀 0x48 得到最後一次讀出的 RX byte（`last_rx_byte`，不會從 FIFO 取）；其他位址讀到 `0xDEADBEEF`。APB 回應延遲兩拍（`data_pready_reg`）。狀態旗標都是 sticky：TX FIFO 空 / 幾乎滿 / 幾乎空、RX 同位元錯、frame 錯、glitch 錯、TX / RX 溢位，一旦發生就保持，直到軟體寫對應的清除位元（FIFO reset 也會清除 FIFO 相關的旗標）。`rx_fifo_level` 自己追蹤 RX FIFO 筆數（寫加一、讀減一）。

## 運作機制

FIFO 深度 256（模擬 64）。`uart_irq` 進事件向量 bit 4。

### UART 收發

## 暫存器

[暫存器位址與欄位](uart_ctrl_fsm-regs.md)：`u_reg_map`，共 10 個暫存器。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`uart_ctrl_inst`）
