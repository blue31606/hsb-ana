# `axis_ftr`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › **`axis_ftr`**（`axis_append_ftr`）

## 功能綜觀

**在封包尾端附加 footer（例如 ICRC）：依最後一拍已用的 byte 數決定 footer 接在哪裡，必要時多出一拍。**

## 方塊圖

[![axis_ftr block view](axis_ftr.svg)](axis_ftr.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**決定要附加在封包尾端的 footer 位元組怎麼對齊。** 最後一個 beat（`tlast`）且 `i_ftr_en` 時，footer 依該 beat 已用的 byte 數 `idx` 左移 `idx×8` bit，接在資料後面；若同一 beat 放不下，狀態機進 `APPEND_FTR`，下一拍再把剩下的部分右移 `r_idx×8` bit 送出（多出一個 beat）。

## 相關

被誰使用：[`roce_icrc`](roce_icrc.md)（`axis_append_ftr`）
