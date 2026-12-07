# `odd_even_gen`

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › [`packetizer`](packetizer.md) › **`odd_even_gen`**（`sort_inst`）

## 功能綜觀

**Batcher odd-even merge 排序網路，在 `packetizer` 中當作可程式化的置換網路：依每級的選擇訊號交換相鄰元素，把 `SORT_RESOLUTION` 位元的單位重新排列。** 每 `PIPE_DEPTH` 級插一級暫存器。

## 方塊圖

[![odd_even_gen block view](odd_even_gen.svg)](odd_even_gen.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

**只有兩行接線**：把輸入的 `sel`（目前是奇數還是偶數行）與 `bypass` 放進延遲管線的第 0 級（`selq[0]`、`bq[0]`），後面的級數在 generate 迴圈裡逐拍往後推，讓這兩個控制訊號與資料的管線延遲對齊。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>1 組條件：PIPE_DEPTH / SORT_DEPTH</summary>

### `PIPE_DEPTH` / `SORT_DEPTH`

排序網路每 `PIPE_DEPTH` 級（或 `SORT_DEPTH == 1` 時每級）插入一級暫存器，資料、bypass 與選擇訊號一起打拍；其餘級為組合邏輯。

**只改變本模組自己邏輯的條件**：`(q%PIPE_DEPTH)==(PIPE_DEPTH-1) || (SORT_DEPTH==1)`、以上條件都不成立（`else`）。

設定值：

- `PIPE_DEPTH` 預設 `3`
- `packetizer` 的 `sort_inst` 傳入 `SORT_PIPE_DEPTH`
- `SORT_DEPTH` 預設 `21`
- `packetizer` 的 `sort_inst` 傳入 `SORT_DEPTH`

</details>

## 相關

被誰使用：[`packetizer`](packetizer.md)（`sort_inst`）
