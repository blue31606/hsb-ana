# `axis_gearbox`

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › **`axis_gearbox`**（`u_axis_in_gearbox`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_gearbox.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_gearbox.sv)（346 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_gearbox block view](axis_gearbox.svg)](axis_gearbox.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 運作

AXI-Stream 寬度轉換。

| 情況 | 做法 |
|---|---|
| 輸入 = 輸出寬度 | 直接接線 |
| 放寬且為整數倍（例如 64 → 512） | 依序把 `DOUT/DIN` 拍輸入填進一拍輸出（`cnt_r` 指位置），填滿或遇到 `tlast` 就送出；未填的 byte `tkeep` 為 0 |
| 縮窄且為整數倍（例如 512 → 64） | 一拍輸入拆成多拍輸出，依 `tkeep` 送到最後一個有效 byte 為止 |
| 非整數倍 | 用 `DIN + DOUT` 寬的暫存區累積 byte，夠一拍輸出就送；`tlast` 時把剩餘的一次清出（flush） |

`tuser`：整數倍時直接帶過；`USER_LAST_BEAT_MASK` 標出只在封包最後一拍有效的 `tuser` 位元。用在 `axis_buffer` 與 `axis_buffer_tx` 的兩端（進 FIFO 前放寬、出 FIFO 後縮回）。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DIN_WIDTH` | `8` |  |
| `DOUT_WIDTH` | `32` |  |
| `W_USER` | `1` |  |
| `USER_LAST_BEAT_MASK` | `'0` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`axis_buffer`](axis_buffer.md) | [`u_axis_in_gearbox`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L94) | `DIN_WIDTH = IN_DWIDTH`、`DOUT_WIDTH = CENTER_WIDTH`、`W_USER = IN_W_USER` |
| [`axis_buffer`](axis_buffer.md) | [`u_axis_out_gearbox`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L499) | `DIN_WIDTH = CENTER_WIDTH`、`DOUT_WIDTH = OUT_DWIDTH`、`W_USER = CENTER_WUSER`、`USER_LAST_BEAT_MASK = CENTER_USER_LAST_BEAT_MASK` |
| [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md) | [`u_axis_in_gearbox`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L108) | `DIN_WIDTH = IN_DWIDTH`、`DOUT_WIDTH = CENTER_WIDTH`、`W_USER = W_USER` |
| [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md) | [`u_axis_out_gearbox`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L337) | `DIN_WIDTH = CENTER_WIDTH`、`DOUT_WIDTH = OUT_DWIDTH`、`W_USER = W_USER` |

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
