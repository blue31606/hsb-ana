# `dp_pkt_top`：狀態 RAM（sts_ram）

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **狀態 RAM（sts_ram）**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：psn・buf_ptr・vaddr・frame_num

每個 VP 一筆的狀態：PSN、下一個寫入位址（`vaddr`）、`buf_ptr`、frame 編號與旗標。header FSM 在 LOAD_STS 讀出，在 STORE 寫回（見 [header FSM](dp_pkt_top-fsm.md)）。

[![狀態 RAM（sts_ram）](dp_pkt_top-sts.svg)](dp_pkt_top-sts.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 與其他邏輯的關係

| 對象 | 關係 |
|---|---|
| [header FSM（roce_state）](dp_pkt_top-fsm.md) | 讀（LOAD_STS）／回寫（STORE） |
