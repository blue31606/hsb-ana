# `cam`

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › **`cam`**（`routing_cam`）

原始碼：[`fpga/nv_hsb_ip/misc/cam.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv)（116 行）。分類：周邊介面。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![cam block view](cam.svg)](cam.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](cam-logic.md) | 小型 CAM（內容定址記憶體）。 |

## 運作

小型 CAM（內容定址記憶體）。查詢是組合邏輯：逐一比對每個有效項目（`VALID_IDX` 位元為 1）的 key 與 `i_key`，命中就給出 `match_val` 與項目編號 `match_idx`（多個命中時取最後一個）；結果打一拍後輸出成 `o_data_val` 與 `o_data`。寫入（`i_wr`）也打一拍：若找得到空位（`empty_val`）且 key 不存在（`!match_val_reg`），把 `{valid, data, key}` 寫進空位；key 已存在就不寫（不更新）。`i_del` 且命中時把該項目清 0。容量由 `DEPTH` 決定，滿了之後新的 key 不會被寫入。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `1` | Width of Search Data |
| `W_KEY` | `48` | Width of Return Data |
| `DEPTH` | `32` | Number of CAM Cells |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`routing_table`](../routing_table/README.md) | [`routing_cam`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L182) | `W_DATA = N_INPT`、`W_KEY = 48`、`DEPTH = DEPTH` |

## 注意事項

### BR-8

**中（啟用時）**｜未命中時輸出 `ram[0]`；CAM 填滿 64 筆後，未知目的位址都送往 entry 0 的埠

- 觸發條件：SIF 端學到 64 個以上 MAC
- 確認方法：R
- 建議修正：`routing_table` 依 `cam_data_val` 決定，未命中時丟棄

## 埠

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

## 被誰使用

- [`routing_table`](../routing_table/README.md)：`routing_cam`
