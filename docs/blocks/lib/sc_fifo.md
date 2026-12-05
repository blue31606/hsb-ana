# `sc_fifo`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`sc_fifo`**（`ipv4_buffer`）

原始碼：[`fpga/nv_hsb_ip/misc/sc_fifo.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv)（211 行）。分類：緩衝・記憶體。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![sc_fifo block view](sc_fifo.svg)](sc_fifo.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](sc_fifo-logic.md) | 單時脈 FIFO：`wr_en = wr & ~full` 時寫 `mem[wr_ptr]`、指標前進 |

## 說明

### `sc_fifo`

- 深度向上取 2 的冪次；`dout` 是暫存輸出（`rd` 的下一拍有效，`dval` 同時拉高）。
- `empty`、`full`、`afull`、`aempty` 都是暫存輸出，比 `count` 晚一拍。
- 寫滿 / 讀空時忽略操作，`over` / `under` 指示。

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `wr` | 輸入 | 1 |
| `din` | 輸入 | `[DATA_WIDTH-1:0]` |
| `full` | 輸出 | 1 |
| `afull` | 輸出 | 1 |
| `over` | 輸出 | 1 |
| `rd` | 輸入 | 1 |
| `dout` | 輸出 | `[DATA_WIDTH-1:0]` |
| `dval` | 輸出 | 1 |
| `empty` | 輸出 | 1 |
| `aempty` | 輸出 | 1 |
| `under` | 輸出 | 1 |
| `count` | 輸出 | `[ADDR_WIDTH-1:0]` |

## 被誰使用

- [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)：`u_ctrl_evt_fifo`
- [`axis_buffer`](axis_buffer.md)：`axis_buffer_sc`、`latency_buffer`
- [`moving_avg`](moving_avg.md)：`dly_buffer`
- [`roce_ack`](../rx_parser/roce_ack.md)：`err_fifo`
- [`bridge_pkt_proc`](../bridge_pkt_proc/README.md)：`dest_buffer`、`ptp_del_req_buffer`
- [`rx_parser`](../rx_parser/README.md)：`ipv4_buffer`、`fcs_buffer`、`hdr_buffer`
- [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)：`axis_buffer_sc`
- [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)：`tx_fifo`、`rx_fifo`
