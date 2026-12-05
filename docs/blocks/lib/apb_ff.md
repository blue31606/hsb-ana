# `apb_ff`

位置：[`HOLOLINK_top`](../README.md) › [`apb_intc_top`](apb_intc_top.md) › **`apb_ff`**（`u_apb_ff_lvl2`）

原始碼：[`fpga/nv_hsb_ip/lib_apb/apb_ff.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv)（55 行）。分類：控制・暫存器（APB）。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![apb_ff block view](apb_ff.svg)](apb_ff.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](apb_ff-logic.md) | 把暫存一拍的 APB 請求（`apb_m2s_q`）逐欄位接到輸出 `o_apb_m2s`… |

## 運作

把暫存一拍的 APB 請求（`apb_m2s_q`）逐欄位接到輸出 `o_apb_m2s`：`psel`、`penable`、`paddr`、`pwdata`、`pwrite` 都晚一拍送出，用來切斷 APB 匯流排上的長組合路徑。回應方向（`s2m`）在暫存器那段處理，這裡只做請求側的輸出接線。

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_m2s` | 輸出 | `apb_m2s` |
| `i_apb_s2m` | 輸入 | `apb_s2m` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |

## 被誰使用

- [`apb_intc_top`](apb_intc_top.md)：`u_apb_ff_lvl2`
