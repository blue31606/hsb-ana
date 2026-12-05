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

## 運作

單時脈 FIFO：`wr_en = wr & ~full` 時寫 `mem[wr_ptr]`、指標前進；`rd_en = rd & ~empty` 時讀出 `dout`，下一拍 `dval`。`count` 是目前筆數；`full` / `empty` / `afull` / `aempty` 都是暫存器輸出，由「下一拍的筆數」加上這拍是否還在讀寫算出，不會有組合路徑。依參數選擇記憶體樣式（LUT / block RAM / 一般）與同步或非同步 reset。`over` / `under` 標出滿時寫、空時讀的錯誤請求。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `16` |  |
| `FIFO_DEPTH` | `512` |  |
| `ALMOST_FULL` | `FIFO_DEPTH-4` |  |
| `ALMOST_EMPTY` | `4` |  |
| `SYNC_DEPTH` | `2` |  |
| `RST_SYNC` | `#quot; #quot;` | #quot;TRUE#quot;#124;#quot;FALSE#quot; |
| `MEM_STYLE` | `#quot; #quot;` | #quot;LUT#quot;#124;#quot;BLOCK#quot; |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md) | [`u_ctrl_evt_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L313) | `DATA_WIDTH = W_FIFO`、`FIFO_DEPTH = W_EVENT`、`MEM_STYLE = #quot; #quot;` |
| [`axis_buffer`](axis_buffer.md) | [`axis_buffer_sc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L178) | `DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = #quot; #quot;` |
| [`axis_buffer`](axis_buffer.md) | [`latency_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L433) | `DATA_WIDTH = LATENCY_CNT_WIDTH`、`FIFO_DEPTH = 8` |
| [`moving_avg`](moving_avg.md) | [`dly_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L135) | `DATA_WIDTH = W_DATA`、`FIFO_DEPTH = AVG_DEPTH`、`ALMOST_FULL = AVG_DEPTH - 2`、`ALMOST_EMPTY = 2`、`MEM_STYLE = #quot; #quot;` |
| [`roce_ack`](../rx_parser/roce_ack.md) | [`err_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L415) | `DATA_WIDTH = 1`、`FIFO_DEPTH = META_FIFO_DEPTH`、`MEM_STYLE = #quot; #quot;` |
| [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) | [`dest_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L211) | `DATA_WIDTH = TOTAL_TX`、`FIFO_DEPTH = 31` |
| [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) | [`ptp_del_req_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L764) | `DATA_WIDTH = NUM_SENSOR`、`FIFO_DEPTH = NUM_SENSOR*2` |
| [`rx_parser`](../rx_parser/README.md) | [`ipv4_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L384) | `DATA_WIDTH = 1`、`FIFO_DEPTH = META_FIFO_DEPTH` |
| [`rx_parser`](../rx_parser/README.md) | [`fcs_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L404) | `DATA_WIDTH = 2`、`FIFO_DEPTH = META_FIFO_DEPTH` |
| [`rx_parser`](../rx_parser/README.md) | [`hdr_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L570) | `DATA_WIDTH = AXI_HDR_WIDTH`、`FIFO_DEPTH = META_FIFO_DEPTH` |
| [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md) | [`axis_buffer_sc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L193) | `DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = #quot; #quot;` |
| [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md) | [`tx_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L263) | `DATA_WIDTH = 8`、`FIFO_DEPTH = FIFO_DEPTH`、`ALMOST_FULL = FIFO_DEPTH-1`、`ALMOST_EMPTY = 1`、`MEM_STYLE = #quot; #quot;` |
| [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md) | [`rx_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L318) | `DATA_WIDTH = 8`、`FIFO_DEPTH = FIFO_DEPTH`、`ALMOST_FULL = FIFO_DEPTH-1`、`ALMOST_EMPTY = 1`、`MEM_STYLE = #quot; #quot;` |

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
