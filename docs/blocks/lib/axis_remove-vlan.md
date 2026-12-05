# `axis_remove`：VLAN 移除

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_remove`](axis_remove.md) › **VLAN 移除**

`rx_parser` 用它去掉 byte 12–15 的 VLAN tag：每個封包在第一拍決定要不要移除，之後的資料整體提前 4 byte，原最後一拍放不下時多送一拍。插入的對應機制見 `eth_pkt` 的 VLAN 細節圖。

[![VLAN 移除](axis_remove-vlan.svg)](axis_remove-vlan.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。
