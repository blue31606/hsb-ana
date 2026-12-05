# `routing_table`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/routing_table/routing_table.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv)（241 行）。上層：[`HOLOLINK_top`](../README.md)（`u_routing_table`）。行為說明見 [bridge](../../modules/bridge.md)。

[![routing_table block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `axis_to_destmac` | `axis_to_vec` | for（i<N_INPT） | [L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L68-L71) |  |
| `u_rrarb_host` | `rrarb` |  | [L136](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L136-L138) |  |
| `u_rrarb_sensor` | `rrarb` |  | [L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L147-L149) |  |
| `routing_cam` | `cam` |  | [L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L178-L182) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `routing_cam` | `本層邏輯` | cam_data_val, cam_rd_data | `cam_data_val`、`cam_rd_data` |
| `u_rrarb_host` | `本層邏輯` | dest_val | `dest_val` |
| `axis_to_destmac` | `本層邏輯` | hdr_data, hdr_valid | `hdr_data`、`hdr_valid` |
| `i_axis_*（輸入）` | `axis_to_destmac` | axis | `axis_handshake`、`i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser` |
| `其他（輸入）` | `本層邏輯` | i_mac_addr | `i_mac_addr` |
| `其他（輸入）` | `u_rrarb_host` | i_mac_req | `i_mac_req` |
| `u_rrarb_sensor` | `本層邏輯` | mac_grant, wr_idx | `mac_grant`、`wr_idx` |
| `本層邏輯` | `routing_cam` | 4 條訊號 | `cam_del`、`r_cam_key`、`r_cam_wr`、`r_cam_wr_data` |
| `本層邏輯` | `u_rrarb_sensor` | mac_valid, rrarb_idle | `mac_valid`、`rrarb_idle` |
| `本層邏輯` | `其他（輸出）` | 4 條訊號 | `o_chk_del_req`、`o_dest_port`、`o_dest_val`、`o_is_del_req` |
| `本層邏輯` | `u_rrarb_host` | rrarb_idle | `rrarb_idle` |

</details>
