# `dpll`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`dpll`**（`u_dpll`）

原始碼：[`fpga/nv_hsb_ip/ptp/dpll.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv)（113 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![dpll block view](dpll.svg)](dpll.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](dpll-logic.md) | 本模組自己的 assign / always（逐行列出） |

## 注意事項

### NT-7

**註**｜增益註解與實際（暫存器）不符；`ptp_ctrl_pcp`、`i_enable` 沒有作用

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `cfg_gain_1_en` | 輸入 | 1 |
| `cfg_gain_2_en` | 輸入 | 1 |
| `cfg_gain_1` | 輸入 | `[31:0]` |
| `cfg_gain_2` | 輸入 | `[31:0]` |
| `i_pd_vld` | 輸入 | 1 |
| `i_pd` | 輸入 | `[W_FA-1:0]` |
| `o_fa_vld` | 輸出 | 1 |
| `o_fa` | 輸出 | `[W_FA-1:0]` |

## 被誰使用

- [`ptp_top`](README.md)：`u_dpll`
