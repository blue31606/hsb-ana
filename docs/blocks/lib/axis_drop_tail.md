# `axis_drop_tail`

位置：[`HOLOLINK_top`](../README.md) › [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md) › **`axis_drop_tail`**（`stx_axis_drop_tail`）

## 功能綜觀

**去掉每個封包最後 `DROP_WIDTH` 位元（例如 FCS、ICRC）：資料延遲幾拍，看到 `tlast` 時就能決定尾端位置，修正最後一拍的 `tkeep` 與 `tlast`。**

## 方塊圖

[![axis_drop_tail block view](axis_drop_tail.svg)](axis_drop_tail.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**把每個封包最後 `DROP_BYTES` 個 byte（例如 FCS）去掉。** 資料先經 `DROP_CYCLES` 級管線延遲（`reg_axis_*`），等到看到輸入的 `tlast` 時就知道尾端在哪：用輸入 `tkeep` 右移 `DROP_MOD` 算出新的最後一拍 `tkeep`（`tkeep_calc`），並由 `tlast_seen` 的移位樣式決定輸出 `tlast` 提早落在哪一拍。若要去掉的 byte 剛好佔滿一整拍（`drop_full_cycle`），那一拍的 `tvalid` 被拿掉，`tlast` 移到前一拍並改用 `tkeep_remaining`。前一包的 `tlast` 還在管線裡時又來新包的 `tlast`，就先記成 `tlast_pending` / `tkeep_pending`，等前一包離開再處理，所以背對背的短封包也正確。

去掉尾端 `DROP_WIDTH` bit。用 `⌈DROP_WIDTH/DWIDTH⌉ + 1` 級延遲線，看到 `tlast` 後回頭調整最後一兩拍的 `tkeep` / `tlast`；最後一拍全部屬於被丟的部分時整拍不送。**沒有 `tready`**。

## 相關

被誰使用：[`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md)（`stx_axis_drop_tail`）
