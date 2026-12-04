# `routing_table`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/routing_table/routing_table.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv)（241 行）。上層：[`HOLOLINK_top`](../README.md)（`u_routing_table`）。行為說明見 [bridge](../../modules/bridge.md)。

```mermaid
flowchart LR
  in0(["i_axis_*"])
  in1(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0["axis_to_destmac<br/>axis_to_vec ×N"]
  n1["u_rrarb_host<br/>rrarb"]
  n2["u_rrarb_sensor<br/>rrarb"]
  n3["routing_cam<br/>cam"]
  out7(["其他"])
  in0 -->|"axis"| n0
  in1 -.->|"i_mac_addr"| logic
  in1 -.->|"i_mac_req"| n1
  logic -.->|"rrarb_idle"| n1
  logic -.->|"mac_valid, rrarb_idle"| n2
  logic -.->|"4 條訊號"| n3
  logic -.->|"4 條訊號"| out7
  n0 -.->|"hdr_data, hdr_valid"| logic
  n1 -.->|"dest_val"| logic
  n2 -.->|"mac_grant, wr_idx"| logic
  n3 -.->|"cam_data_val, cam_rd_data"| logic
  classDef cond stroke-dasharray: 5 5
```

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
