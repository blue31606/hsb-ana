# `axis_mask`

位置：[`HOLOLINK_top`](../README.md) › [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) › **`axis_mask`**（`axis_ptp_mask`）

## 功能綜觀

**對封包開頭前 `MASK_CYCLES` 拍的資料套用遮罩（OR / AND / XOR），用於 ICRC 計算時把不參與的欄位設為固定值。**

## 方塊圖

[![axis_mask block view](axis_mask.svg)](axis_mask.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**對封包開頭的前 `MASK_CYCLES` 拍套用遮罩：`STATE_MASK` 時每拍把 `i_mask` 的第 `cnt` 段依參數 `OP` 做 OR / AND / XOR 到 `tdata`**，`cnt` 每拍加一；數完後（封包還沒結束）進 `STATE_SEND` 原樣通過，看到 `tlast` 回 `STATE_MASK` 並把 `cnt` 清 0，等下一個封包。`i_mask_en` 為 0 時完全不改資料。常用來改寫 header 欄位（例如把某些位元強制成固定值）。

## 相關

被誰使用：[`roce_icrc`](roce_icrc.md)（`axis_mask_data`）；[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`axis_ptp_mask`）
