# `vec_to_axis_dyn_len`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`ptp_egress`](../ptp_top/ptp_egress.md) › **`vec_to_axis_dyn_len`**（`req_to_axis`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv)（121 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![vec_to_axis_dyn_len block view](vec_to_axis_dyn_len.svg)](vec_to_axis_dyn_len.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](vec_to_axis_dyn_len-logic.md) | 本模組自己的 assign / always（逐行列出） |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `trigger` | 輸入 | 1 |
| `data` | 輸入 | `[DATA_WIDTH-1:0]` |
| `byte_len` | 輸入 | `[$clog2(DATA_WIDTH/8+1)-1:0]` |
| `tuser` | 輸入 | `[W_USER-1:0]` |
| `is_busy` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[(AXI_DWIDTH/8)-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

## 被誰使用

- [`ptp_egress`](../ptp_top/ptp_egress.md)：`req_to_axis`
