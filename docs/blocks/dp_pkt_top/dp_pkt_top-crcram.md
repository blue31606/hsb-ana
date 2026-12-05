# `dp_pkt_top`：CRC RAM（crc_ram）

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **CRC RAM（crc_ram）**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：frame CRC 中間值

每個 VP 一筆的 frame CRC 中間值。`dp_pkt` 每送一包就更新 CRC；header FSM 在 LOAD_STS 把上一包算好的 CRC 寫回，frame 結束時由 metadata 帶給 host。

[![CRC RAM（crc_ram）](dp_pkt_top-crcram.svg)](dp_pkt_top-crcram.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 與其他邏輯的關係

| 對象 | 關係 |
|---|---|
| [header FSM（roce_state）](dp_pkt_top-fsm.md) | 讀／回寫 |
