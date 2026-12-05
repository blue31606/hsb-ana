# `eth_pkt`：VLAN 插入

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](README.md) › **VLAN 插入**

每個來源用自己的 `tuser`（17 bit：`{插入, TCI}`）決定要不要帶 VLAN；`u_vlan_add`（`axis_insert`）在封包第一拍鎖住這個決定，在 byte 12（兩個 MAC 位址之後）插入 `81 00` 與 TCI，之後的 byte 全部往後移 4 byte。插入點落在第幾拍由 `HOST_WIDTH` 決定，所以 64 bit 與 512 bit 走不同的狀態；原最後一拍放不下時多送一拍。

[![VLAN 插入](eth_pkt-vlan.svg)](eth_pkt-vlan.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。
