# `prbs_lfsr_hc`

位置：[`HOLOLINK_top`](../README.md) › [`data_gen`](README.md) › **`prbs_lfsr_hc`**（`u_prbs_lfsr_hc`）

## 功能綜觀

**並行 PRBS 產生器：每拍依目前狀態以展開的 XOR 方程式產生 `DATA_WIDTH` 位元的偽隨機序列。**

## 方塊圖

[![prbs_lfsr_hc block view](prbs_lfsr_hc.svg)](prbs_lfsr_hc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

**PRBS31 產生器的一步（純組合邏輯）**：多項式 x³¹ + x²⁸ + 1，輸入目前的 31 bit 狀態 `state_in`，一次前進 `DATA_WIDTH`（8 或 16）bit，輸出下一個狀態 `state_out`；`data_in` 會一起 XOR 進去（測試資料產生時為 0）。`data_gen` 每送一拍用它前進，輸出取狀態的反相當測試資料。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>1 組條件：DATA_WIDTH</summary>

### `DATA_WIDTH`

依 `DATA_WIDTH` 選擇一組展開後的 PRBS XOR 方程式，每拍產生 `DATA_WIDTH` 位元；只有列出的寬度有實作。

**只改變本模組自己邏輯的條件**：`DATA_WIDTH==8`、`DATA_WIDTH==16`、以上條件都不成立（`else`）。

設定值：

- `DATA_WIDTH` 預設 `8`
- `data_gen` 的 `u_prbs_lfsr_hc` 傳入 `GEN_DWIDTH`

</details>

## 相關

被誰使用：[`data_gen`](README.md)（`u_prbs_lfsr_hc`）
