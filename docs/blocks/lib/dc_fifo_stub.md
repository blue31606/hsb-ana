# `dc_fifo_stub`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/misc/dc_fifo_stub.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv)（89 行）。上層：[`axis_buffer`](axis_buffer.md)（`axis_buffer_cdc`、`latency_buffer`）、[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`axis_buffer_cdc`）。行為說明見 [lib](../../modules/lib.md)。

[![dc_fifo_stub block view](dc_fifo_stub.svg)](dc_fifo_stub.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_dc_fifo` | `dc_fifo_generic` |  | [L52](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv#L52-L58) | [dc_fifo_generic](dc_fifo_generic.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_dc_fifo` | `其他（輸出）` | aempty 等 10 條 | `aempty`、`afull`、`empty`、`full`、`over`、`rdcount`、`rddout`、`rdval` …（共 10） |
| `其他（輸入）` | `u_dc_fifo` | rden 等 3 條 | `rden`、`wrdin`、`wren` |

</details>
