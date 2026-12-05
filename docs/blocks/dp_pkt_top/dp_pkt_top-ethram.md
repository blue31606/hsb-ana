# `dp_pkt_top`：Eth RAM（eth_ram）

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **Eth RAM（eth_ram）**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：MAC・IP・UDP・checksum・VLAN

每個 VP 的 Ethernet / IPv4 / UDP 標頭快取：dest MAC、IP、UDP 埠、預先算好的 IPv4 checksum 與 VLAN。header FSM 在 `fsm_cnt` 17 寫入；中間封包只讀前 7 個設定 word，其餘欄位直接用這份快取（見 [header FSM](dp_pkt_top-fsm.md) 與 [header 組裝](dp_pkt_top-header.md)）。

[![Eth RAM（eth_ram）](dp_pkt_top-ethram.svg)](dp_pkt_top-ethram.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 與其他邏輯的關係

| 對象 | 關係 |
|---|---|
| [header FSM（roce_state）](dp_pkt_top-fsm.md) | 寫（fsm_cnt 17）／讀 |
