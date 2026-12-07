# `apb_ff`

位置：[`HOLOLINK_top`](../README.md) › [`apb_intc_top`](apb_intc_top.md) › **`apb_ff`**（`u_apb_ff_lvl2`）

## 功能綜觀

**APB 請求的一級暫存：`psel`、`penable`、`paddr`、`pwdata`、`pwrite` 晚一拍送出，用來切斷 APB 匯流排上的長路徑。**

## 方塊圖

[![apb_ff block view](apb_ff.svg)](apb_ff.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**把暫存一拍的 APB 請求（`apb_m2s_q`）逐欄位接到輸出 `o_apb_m2s`：`psel`、`penable`、`paddr`、`pwdata`、`pwrite` 都晚一拍送出**，用來切斷 APB 匯流排上的長組合路徑。回應方向（`s2m`）在暫存器那段處理，這裡只做請求側的輸出接線。

## 相關

被誰使用：[`apb_intc_top`](apb_intc_top.md)（`u_apb_ff_lvl2`）
