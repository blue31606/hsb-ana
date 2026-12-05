# `moving_avg`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/misc/moving_avg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv)（156 行）。上層：[`ptp_calc`](../ptp_top/ptp_calc.md)（`u_moving_avg`）。

[![moving_avg block view](moving_avg.svg)](moving_avg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `dly_buffer` | `sc_fifo` |  | [L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L129-L135) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `dly_buffer` | `本層邏輯` | fifo_rddata、fifo_rdval | `fifo_rddata`、`fifo_rdval` |
| `其他（輸入）` | `本層邏輯` | i_cfg_avg_fact 等 3 條 | `i_cfg_avg_fact`、`i_data`、`i_data_vld` |
| `本層邏輯` | `dly_buffer` | data_reg 等 3 條 | `data_reg`、`fifo_rden`、`fifo_wren` |
| `本層邏輯` | `其他（輸出）` | o_data、o_data_vld | `o_data`、`o_data_vld` |

</details>
