# `eth_pkt`：VLAN 插入

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](README.md) › **VLAN 插入**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`eth_pkt`](README.md)。

## 概要

每個來源用自己的 `tuser`（17 bit：`{插入, TCI}`）決定要不要帶 VLAN；`u_vlan_add`（`axis_insert`）在封包第一拍鎖住這個決定，在 byte 12（兩個 MAC 位址之後）插入 `81 00` 與 TCI，之後的 byte 全部往後移 4 byte。插入點落在第幾拍由 `HOST_WIDTH` 決定，所以 64 bit 與 512 bit 走不同的狀態；原最後一拍放不下時多送一拍。

## 重點

- **要不要 VLAN 由每個封包自己決定**：來源把 `{插入, TCI}` 放在 `tuser` 裡，不是全域設定。
- **插入 = 在 byte 12 塞 4 byte**：`81 00` + TCI，後面所有資料往後移 4 byte，最後可能多出一拍。
- **Data Plane 的 VLAN 來自設定 RAM 的 `DP_VLAN`**：每個 VP 可以有不同的 VLAN。

## 圖

[![VLAN 插入](eth_pkt-vlan.svg)](eth_pkt-vlan.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 插入的位置與內容

Ethernet 封包的 byte 0–5 是目的 MAC、6–11 是來源 MAC；VLAN tag 插在 byte 12，內容是 `81 00`（TPID）加上 2 byte TCI（PCP[15:13]・DEI[12]・VLAN ID[11:0]）。原本 byte 12 起的 EtherType 與後面所有資料往後移 4 byte。

要不要插、TCI 是什麼，由每個來源送進 `eth_pkt` 的 `tuser` 決定（`{插入, TCI}`）。Data Plane（`dp_pkt_top`）的 `tuser` 取自設定 RAM 的 `DP_VLAN`：4K 模式下 [15:0] TCI、[16] 插入。

### 逐拍行為（`axis_insert`，`BIT_OFFSET` = 96）

- 封包第一拍：鎖住 `tuser[16]`（這個封包要不要插）。不插就整包原樣通過。
- 64 bit 介面：byte 12 落在第 2 拍（byte 8–15），這一拍輸出 `原 byte 8–11 + 81 00 TCI`，之後每拍都是「上一拍高 4 byte + 本拍低 4 byte」。
- 512 bit 介面：插入點在第一拍內，第一拍就是「原 0–11 + tag + 原 12–59」，之後每拍接上一拍溢出的 4 byte。
- 最後一拍：原資料的有效 byte 數加 4 若超過一拍寬度，多送一拍（`tkeep` 只有溢出的那幾個 byte）。
