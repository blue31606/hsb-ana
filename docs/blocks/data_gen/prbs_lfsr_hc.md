# `prbs_lfsr_hc`

位置：[`HOLOLINK_top`](../README.md) › [`data_gen`](README.md) › **`prbs_lfsr_hc`**（`u_prbs_lfsr_hc`）

## 功能綜觀

並行 PRBS 產生器：每拍依目前狀態以展開的 XOR 方程式產生 `DATA_WIDTH` 位元的偽隨機序列。

原始碼：[`fpga/nv_hsb_ip/data_gen/prbs_lfsr_hc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/prbs_lfsr_hc.sv)（118 行）。分類：資料路徑・緩衝。

## 方塊圖

[![prbs_lfsr_hc block view](prbs_lfsr_hc.svg)](prbs_lfsr_hc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 內部運作

PRBS31 產生器的一步（純組合邏輯）：多項式 x³¹ + x²⁸ + 1，輸入目前的 31 bit 狀態 `state_in`，一次前進 `DATA_WIDTH`（8 或 16）bit，輸出下一個狀態 `state_out`；`data_in` 會一起 XOR 進去（測試資料產生時為 0）。`data_gen` 每送一拍用它前進，輸出取狀態的反相當測試資料。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `DATA_WIDTH`

依 `DATA_WIDTH` 選擇一組展開後的 PRBS XOR 方程式，每拍產生 `DATA_WIDTH` 位元；只有列出的寬度有實作。

只有宣告、assign 或 always 的分支：

- `DATA_WIDTH==8`：[L35–L67](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/prbs_lfsr_hc.sv#L35-L67)
- `DATA_WIDTH==16`：[L68–L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/prbs_lfsr_hc.sv#L68-L100)
- 以上條件都不成立（`else`）：[L101–L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/prbs_lfsr_hc.sv#L101-L103)

設定值：

- `DATA_WIDTH` 預設 `8`
- `data_gen` 的 `u_prbs_lfsr_hc` 傳入 `GEN_DWIDTH`

## 參考

<details markdown="1"><summary>參數（1）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `8` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`data_gen`](README.md) | [`u_prbs_lfsr_hc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L236) | `DATA_WIDTH = GEN_DWIDTH` |

</details>

<details markdown="1"><summary>埠（3）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `data_in` | 輸入 | `[DATA_WIDTH-1:0]` |
| `state_in` | 輸入 | `[30:0]` |
| `state_out` | 輸出 | `[30:0]` |

</details>

被誰使用：[`data_gen`](README.md)（`u_prbs_lfsr_hc`）
