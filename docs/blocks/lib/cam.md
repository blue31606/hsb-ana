# `cam`

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › **`cam`**（`routing_cam`）

## 功能綜觀

**小型 CAM（內容定址記憶體）：以 key 查詢時並行比對所有有效項目，命中時給出項目編號與內容；`routing_table` 用來存 MAC 位址。**

## 方塊圖

[![cam block view](cam.svg)](cam.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**小型 CAM（內容定址記憶體）。** 查詢是組合邏輯：逐一比對每個有效項目（`VALID_IDX` 位元為 1）的 key 與 `i_key`，命中就給出 `match_val` 與項目編號 `match_idx`（多個命中時取最後一個）；結果打一拍後輸出成 `o_data_val` 與 `o_data`。寫入（`i_wr`）也打一拍：若找得到空位（`empty_val`）且 key 不存在（`!match_val_reg`），把 `{valid, data, key}` 寫進空位；key 已存在就不寫（不更新）。`i_del` 且命中時把該項目清 0。容量由 `DEPTH` 決定，滿了之後新的 key 不會被寫入。

## 相關

被誰使用：[`routing_table`](../routing_table/README.md)（`routing_cam`）
