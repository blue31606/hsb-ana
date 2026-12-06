# `cam`

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › **`cam`**（`routing_cam`）

## 功能綜觀

小型 CAM（內容定址記憶體）：以 key 查詢時並行比對所有有效項目，命中時給出項目編號與內容；`routing_table` 用來存 MAC 位址。

原始碼：[`fpga/nv_hsb_ip/misc/cam.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv)（116 行）。分類：控制・暫存器・周邊。

## 方塊圖

[![cam block view](cam.svg)](cam.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 內部運作

小型 CAM（內容定址記憶體）。查詢是組合邏輯：逐一比對每個有效項目（`VALID_IDX` 位元為 1）的 key 與 `i_key`，命中就給出 `match_val` 與項目編號 `match_idx`（多個命中時取最後一個）；結果打一拍後輸出成 `o_data_val` 與 `o_data`。寫入（`i_wr`）也打一拍：若找得到空位（`empty_val`）且 key 不存在（`!match_val_reg`），把 `{valid, data, key}` 寫進空位；key 已存在就不寫（不更新）。`i_del` 且命中時把該項目清 0。容量由 `DEPTH` 決定，滿了之後新的 key 不會被寫入。

## 參考

<details markdown="1"><summary>參數（3）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `1` | Width of Search Data |
| `W_KEY` | `48` | Width of Return Data |
| `DEPTH` | `32` | Number of CAM Cells |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`routing_table`](../routing_table/README.md) | [`routing_cam`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L182) | `W_DATA = N_INPT`、`W_KEY = 48`、`DEPTH = DEPTH` |

</details>

<details markdown="1"><summary>埠（8）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_wr` | 輸入 | 1 |
| `i_del` | 輸入 | 1 |
| `i_data` | 輸入 | `[W_DATA-1:0]` |
| `i_key` | 輸入 | `[W_KEY-1:0]` |
| `o_data` | 輸出 | `[W_DATA-1:0]` |
| `o_data_val` | 輸出 | 1 |

</details>

被誰使用：[`routing_table`](../routing_table/README.md)（`routing_cam`）
