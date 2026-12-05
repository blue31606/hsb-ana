# `prbs_lfsr_hc`

位置：[`HOLOLINK_top`](../README.md) › [`data_gen`](README.md) › **`prbs_lfsr_hc`**（`u_prbs_lfsr_hc`）

原始碼：[`fpga/nv_hsb_ip/data_gen/prbs_lfsr_hc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/prbs_lfsr_hc.sv)（118 行）。分類：測試・資料產生。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![prbs_lfsr_hc block view](prbs_lfsr_hc.svg)](prbs_lfsr_hc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `data_in` | 輸入 | `[DATA_WIDTH-1:0]` |
| `state_in` | 輸入 | `[30:0]` |
| `state_out` | 輸出 | `[30:0]` |

## 被誰使用

- [`data_gen`](README.md)：`u_prbs_lfsr_hc`
