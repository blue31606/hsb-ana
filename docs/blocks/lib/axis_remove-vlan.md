# `axis_remove`：VLAN 移除

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_remove`](axis_remove.md) › **VLAN 移除**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`axis_remove`](axis_remove.md)。

## 概要

`rx_parser` 用它去掉 byte 12–15 的 VLAN tag：每個封包在第一拍決定要不要移除，之後的資料整體提前 4 byte，原最後一拍放不下時多送一拍。插入的對應機制見 `eth_pkt` 的 VLAN 細節圖。

## 重點

- `rx_parser` 中的致能條件是 `buf_is_vlan && !buf_is_btx`。
- 移除 byte 12–15，之後的資料往前補 4 byte，最後一拍可能少一拍。
- `o_removed_data` 在 `rx_parser` 中沒有接出；VLAN TCI 由 `rx_parser` 另外從 header 取出（`r_vlan_tci`）。

## 圖

[![VLAN 移除](axis_remove-vlan.svg)](axis_remove-vlan.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 判斷與移除

- `rx_parser` 從 header 判斷 byte 12–13 是否為 `0x8100`（`is_vlan`，[rx_parser.sv#L246](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L246)）；`axis_remove` 的致能是 `buf_is_vlan && !buf_is_btx`——bridge 轉送的封包（btx）保留 VLAN 原樣轉出，其餘移除 byte 12–15。`o_removed_data` 在 `rx_parser` 沒有接，VLAN TCI 由 `rx_parser` 另外從 header 取出（`r_vlan_tci`）。
- 移除後 byte 16 起的資料往前移 4 byte：第一拍（64 bit 介面是第 2 拍）輸出「移除點之前 + 移除點之後」，之後每拍都是「本拍低位 + 上拍高位」。
- 原封包最後一拍的有效 byte 數若 ≤ 4，這些 byte 已併入前一拍，輸出少一拍；`tkeep` 跟著重算。
- 不是 VLAN 封包時整包原樣通過，`o_removed_data` 為 0。
