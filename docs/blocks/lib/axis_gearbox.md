# `axis_gearbox`

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › **`axis_gearbox`**（`u_axis_in_gearbox`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_gearbox.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_gearbox.sv)（346 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_gearbox block view](axis_gearbox.svg)](axis_gearbox.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[DIN_WIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | `[IN_W_USER-1:0]` |
| `i_axis_rx_tkeep` | 輸入 | `[IN_W_KEEP-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[DOUT_WIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[OUT_W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[OUT_W_KEEP-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

## 被誰使用

- [`axis_buffer`](axis_buffer.md)：`u_axis_in_gearbox`、`u_axis_out_gearbox`
- [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)：`u_axis_in_gearbox`、`u_axis_out_gearbox`
