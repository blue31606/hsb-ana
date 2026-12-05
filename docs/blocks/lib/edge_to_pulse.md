# `edge_to_pulse`

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md) › **`edge_to_pulse`**（`uart_int_pulse_gen`）

原始碼：[`fpga/nv_hsb_ip/misc/edge_to_pulse.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/edge_to_pulse.sv)（81 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![edge_to_pulse block view](edge_to_pulse.svg)](edge_to_pulse.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_edge` | 輸入 | `[WIDTH-1:0]` |
| `o_pulse` | 輸出 | `[WIDTH-1:0]` |

## 被誰使用

- [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)：`uart_int_pulse_gen`
