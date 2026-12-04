# `axis_remove`

圖例：藍色雙框是本身還有子 instance 的模組（點了會到它的頁面），白框是葉節點；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；灰色橢圓是本模組的埠；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；粗實線是 axis / APB，灰色虛線是其他訊號，棕色線是人工註解補上的關係。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_remove.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv)（426 行）。上層：[`rx_parser`](../rx_parser/README.md)（`u_vlan_remove`）。

[![axis_remove block view](axis_remove.svg)](axis_remove.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動；雙框節點可點，連到該模組的頁面。原始檔：[`axis_remove.dot`](axis_remove.dot)。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_axis_reg` | `axis_reg` | if（REG） | [L389](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L389-L392) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i_axis_rx_*（輸入）` | `本層邏輯` | axis | `i_axis_rx_tdata` |
| `i_axis_rx_*（輸入）` | `o_axis_tx_*（輸出）` | axis | `o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `i_axis_rx_*（輸入）` | `u_axis_reg` | axis | `tkeep`、`tlast`、`tuser`、`tvalid` |
| `其他（輸入）` | `o_axis_tx_*（輸出）` | 3 條訊號 | `o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tvalid` |
| `其他（輸入）` | `其他（輸出）` | o_gated_enable | `o_gated_enable` |
| `其他（輸入）` | `u_axis_reg` | 3 條訊號 | `tkeep`、`tlast`、`tvalid` |
| `u_axis_reg` | `o_axis_tx_*（輸出）` | axis | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `本層邏輯` | `其他（輸出）` | o_removed_data | `o_removed_data` |
| `本層邏輯` | `u_axis_reg` | axis | `tdata` |

</details>
