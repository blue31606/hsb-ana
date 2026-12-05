# `axis_remove`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_remove.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv)（426 行）。上層：[`rx_parser`](../rx_parser/README.md)（`u_vlan_remove`）。

[![axis_remove block view](axis_remove.svg)](axis_remove.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節：VLAN 移除

`rx_parser` 用它去掉 byte 12–15 的 VLAN tag：每個封包在第一拍決定要不要移除，之後的資料整體提前 4 byte，原最後一拍放不下時多送一拍。插入的對應機制見 `eth_pkt` 的 VLAN 細節圖。

[![VLAN 移除](axis_remove_vlan.svg)](axis_remove_vlan.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_axis_reg` | `axis_reg` | if（REG） | [L389](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L389-L392) | [axis_reg](axis_reg.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i_axis_rx_*（輸入）` | `本層邏輯` | i_axis_rx_* | `i_axis_rx_tdata` |
| `i_axis_rx_*（輸入）` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `i_axis_rx_*（輸入）` | `u_axis_reg` | tkeep_*、tlast_* 等 4 組 | `tkeep`、`tlast`、`tuser`、`tvalid` |
| `其他（輸入）` | `o_axis_tx_*（輸出）` | o_axis_tx_tkeep 等 3 條 | `o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tvalid` |
| `其他（輸入）` | `其他（輸出）` | o_gated_enable | `o_gated_enable` |
| `其他（輸入）` | `u_axis_reg` | tkeep 等 3 條 | `tkeep`、`tlast`、`tvalid` |
| `u_axis_reg` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `本層邏輯` | `其他（輸出）` | o_removed_data | `o_removed_data` |
| `本層邏輯` | `u_axis_reg` | tdata_* | `tdata` |

</details>
