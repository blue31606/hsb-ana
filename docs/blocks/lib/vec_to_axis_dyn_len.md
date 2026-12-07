# `vec_to_axis_dyn_len`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`ptp_egress`](../ptp_top/ptp_egress.md) › **`vec_to_axis_dyn_len`**（`req_to_axis`）

## 功能綜觀

**`vec_to_axis` 的可變長度版本：啟動時鎖存資料與 byte 長度，依長度決定送幾拍與最後一拍的 `tkeep`。**

## 方塊圖

[![vec_to_axis_dyn_len block view](vec_to_axis_dyn_len.svg)](vec_to_axis_dyn_len.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**長度可變版本的 vec_to_axis**：`trigger` 上升沿時鎖存 `data`、`tuser` 與 `byte_len`，算出要送幾拍（`r_d_cycles`，不足一拍算一拍）與最後一拍的 `tkeep`（`~('1 << byte_len 的餘數)`）。之後每拍送 `r_data` 的第 `cnt` 段，最後一拍拉 `tlast`；長度剛好是整拍倍數時最後一拍 `tkeep` 全 1。`tuser` 整包都帶著觸發時的值，`is_busy` 表示正在送。

## 相關

被誰使用：[`ptp_egress`](../ptp_top/ptp_egress.md)（`req_to_axis`）
