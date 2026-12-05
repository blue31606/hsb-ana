# `dc_fifo_stub`

位置：[`HOLOLINK_top`](../README.md) › [`streaming_cdc`](streaming_cdc.md) › **`dc_fifo_stub`**（`u_dc_fifo_stub`）

原始碼：[`fpga/nv_hsb_ip/misc/dc_fifo_stub.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv)（89 行）。分類：緩衝・記憶體。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![dc_fifo_stub block view](dc_fifo_stub.svg)](dc_fifo_stub.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_dc_fifo` | [`dc_fifo_generic`](dc_fifo_generic.md) |  | [L52](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv#L52-L58) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_dc_fifo` | `其他（輸出）` | aempty 等 10 條 | `aempty`、`afull`、`empty`、`full`、`over`、`rdcount`、`rddout`、`rdval` …（共 10） |
| `其他（輸入）` | `u_dc_fifo` | rden 等 3 條 | `rden`、`wrdin`、`wren` |

</details>

## 埠

<details><summary>17 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `wrclk` | 輸入 | 1 |
| `wrrst` | 輸入 | 1 |
| `wren` | 輸入 | 1 |
| `wrdin` | 輸入 | `[DATA_WIDTH-1:0]` |
| `wrcount` | 輸出 | `[ADDR_WIDTH-1:0]` |
| `full` | 輸出 | 1 |
| `afull` | 輸出 | 1 |
| `over` | 輸出 | 1 |
| `rdclk` | 輸入 | 1 |
| `rdrst` | 輸入 | 1 |
| `rden` | 輸入 | 1 |
| `rddout` | 輸出 | `[DATA_WIDTH-1:0]` |
| `rdval` | 輸出 | 1 |
| `rdcount` | 輸出 | `[ADDR_WIDTH-1:0]` |
| `empty` | 輸出 | 1 |
| `aempty` | 輸出 | 1 |
| `under` | 輸出 | 1 |

</details>

## 被誰使用

- [`axis_buffer`](axis_buffer.md)：`axis_buffer_cdc`、`latency_buffer`
- [`streaming_cdc`](streaming_cdc.md)：`u_dc_fifo_stub`
- [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)：`axis_buffer_cdc`
