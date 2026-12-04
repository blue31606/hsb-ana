# `bridge_pkt_proc`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv)（786 行）。上層：[`HOLOLINK_top`](../README.md)（`u_bridge_pkt_proc`）。行為說明見 [bridge](../../modules/bridge.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_hif_axis_*"])
  in2(["i_sif_axis_*"])
  in3(["其他"])
  lg_logic{{"本層邏輯"}}
  n0[["u_reg_map<br/>s_apb_reg"]]
  n3["u_rrarb_host<br/>rrarb"]
  n4["u_rrarb_sensor<br/>rrarb"]
  n8["ptp_del_req_buffer<br/>sc_fifo"]
  subgraph sg0["gen_hif_rx × NUM_HOST"]
    n1[["u_axis_hif_rx_buffer<br/>axis_buffer"]]
    n2["dest_buffer<br/>sc_fifo"]
  end
  subgraph sg1["gen_hif_mux × NUM_HOST"]
    n5[["u_axis_hif_tx_buffer<br/>axis_buffer"]]
  end
  subgraph sg2["gen_sif_mux × NUM_SENSOR"]
    n6["axis_ptp_mask<br/>axis_mask"]
    n7[["u_axis_sif_tx_buffer<br/>axis_buffer"]]
  end
  out14(["o_hif_axis_*"])
  out15(["o_sif_axis_*"])
  out16(["其他"])
  in0 -->|"APB"| n0
  in1 -->|"axis"| n1
  in2 -->|"axis"| n5
  in3 -.->|"3 條訊號"| lg_logic
  in3 -.->|"i_dest_port, i_dest_val"| n2
  in3 -.->|"rd_ptp_fifo, wr_ptp_fifo"| n8
  lg_logic -.->|"stat_reg"| n0
  lg_logic -.->|"dest_val_reg"| n2
  lg_logic -->|"axis"| n5
  lg_logic -.->|"r_sif_gnt"| n8
  lg_logic -->|"axis"| out14
  lg_logic -.->|"o_mac_addr, o_mac_req"| out16
  n0 -.->|"hif_req"| n3
  n0 -.->|"sif_req"| n4
  n1 -.->|"hif_req"| n3
  n1 -.->|"sif_req"| n4
  n1 -->|"axis"| n5
  n1 -->|"axis +1"| n6
  n2 -.->|"dest_empty"| lg_logic
  n2 -.->|"hif_req"| n3
  n2 -.->|"sif_req"| n4
  n3 -.->|"hif_gnt"| lg_logic
  n4 -.->|"sif_gnt, sif_gnt_idx"| lg_logic
  n5 -.->|"hif_req"| n3
  n5 -.->|"sif_req"| n4
  n5 -->|"axis"| out14
  n6 -->|"axis"| n7
  n7 -.->|"hif_req"| n3
  n7 -.->|"sif_req"| n4
  n7 -->|"axis"| out15
  n8 -.->|"del_req_dval, del_req_val"| lg_logic
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L112](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L112-L117) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_axis_hif_rx_buffer` | `axis_buffer` | for `gen_hif_rx`（i<NUM_HOST） | [L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L184-L189) | [axis_buffer](../lib/axis_buffer.md) |
| `dest_buffer` | `sc_fifo` | for `gen_hif_rx`（i<NUM_HOST） | [L208](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L208-L211) |  |
| `u_rrarb_host` | `rrarb` |  | [L397](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L397-L399) |  |
| `u_rrarb_sensor` | `rrarb` |  | [L417](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L417-L419) |  |
| `u_axis_hif_tx_buffer` | `axis_buffer` | for `gen_hif_mux`（i<NUM_HOST） | [L575](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L575-L582) | [axis_buffer](../lib/axis_buffer.md) |
| `axis_ptp_mask` | `axis_mask` | for `gen_sif_mux`（i<NUM_SENSOR） | [L647](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L647-L651) |  |
| `u_axis_sif_tx_buffer` | `axis_buffer` | for `gen_sif_mux`（i<NUM_SENSOR） | [L670](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L670-L678) | [axis_buffer](../lib/axis_buffer.md) |
| `ptp_del_req_buffer` | `sc_fifo` |  | [L761](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L761-L764) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_map` | `u_rrarb_host` | hif_req | `hif_req` |
| `u_reg_map` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `ptp_del_req_buffer` | `本層邏輯` | del_req_dval, del_req_val | `del_req_dval`、`del_req_val` |
| `dest_buffer` | `本層邏輯` | dest_empty | `dest_empty` |
| `dest_buffer` | `u_rrarb_host` | hif_req | `hif_req` |
| `dest_buffer` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `u_axis_hif_rx_buffer` | `u_axis_hif_tx_buffer` | axis | `hif_mux_axis_tdata`、`hif_mux_axis_tkeep`、`hif_mux_axis_tlast`、`hif_mux_axis_tvalid` |
| `u_axis_hif_rx_buffer` | `axis_ptp_mask` | axis +1 | `ptp_mask`、`sif_mux_axis_tdata`、`sif_mux_axis_tkeep`、`sif_mux_axis_tlast`、`sif_mux_axis_tuser`、`sif_mux_axis_tvalid` |
| `u_axis_hif_rx_buffer` | `u_rrarb_host` | hif_req | `hif_req` |
| `u_axis_hif_rx_buffer` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `u_rrarb_host` | `本層邏輯` | hif_gnt | `hif_gnt` |
| `u_axis_hif_tx_buffer` | `u_rrarb_host` | hif_req | `hif_req` |
| `u_axis_hif_tx_buffer` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `其他（輸入）` | `本層邏輯` | 3 條訊號 | `i_chk_del_req`、`i_dest_info`、`i_ptp_sync_msg` |
| `其他（輸入）` | `ptp_del_req_buffer` | rd_ptp_fifo, wr_ptp_fifo | `rd_ptp_fifo`、`wr_ptp_fifo` |
| `其他（輸入）` | `dest_buffer` | i_dest_port, i_dest_val | `i_dest_port`、`i_dest_val` |
| `i_hif_axis_*（輸入）` | `u_axis_hif_rx_buffer` | axis | `i_hif_axis_tdata`、`i_hif_axis_tkeep`、`i_hif_axis_tlast`、`i_hif_axis_tuser`、`i_hif_axis_tvalid` |
| `i_sif_axis_*（輸入）` | `u_axis_hif_tx_buffer` | axis | `hif_mux_axis_tdata`、`hif_mux_axis_tkeep`、`hif_mux_axis_tlast`、`hif_mux_axis_tvalid` |
| `u_axis_hif_tx_buffer` | `o_hif_axis_*（輸出）` | axis | `o_hif_axis_tdata`、`o_hif_axis_tkeep`、`o_hif_axis_tlast`、`o_hif_axis_tvalid` |
| `u_axis_sif_tx_buffer` | `o_sif_axis_*（輸出）` | axis | `o_sif_axis_tdata`、`o_sif_axis_tkeep`、`o_sif_axis_tlast`、`o_sif_axis_tuser`、`o_sif_axis_tvalid` |
| `u_rrarb_sensor` | `本層邏輯` | sif_gnt, sif_gnt_idx | `sif_gnt`、`sif_gnt_idx` |
| `axis_ptp_mask` | `u_axis_sif_tx_buffer` | axis | `sif_tx_axis_tdata`、`sif_tx_axis_tkeep`、`sif_tx_axis_tlast`、`sif_tx_axis_tuser`、`sif_tx_axis_tvalid` |
| `u_axis_sif_tx_buffer` | `u_rrarb_host` | hif_req | `hif_req` |
| `u_axis_sif_tx_buffer` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `本層邏輯` | `dest_buffer` | dest_val_reg | `dest_val_reg` |
| `本層邏輯` | `u_axis_hif_tx_buffer` | axis | `hif_mux_axis_tuser` |
| `本層邏輯` | `o_hif_axis_*（輸出）` | axis | `o_hif_axis_tuser` |
| `本層邏輯` | `其他（輸出）` | o_mac_addr, o_mac_req | `o_mac_addr`、`o_mac_req` |
| `本層邏輯` | `ptp_del_req_buffer` | r_sif_gnt | `r_sif_gnt` |
| `本層邏輯` | `u_reg_map` | stat_reg | `stat_reg` |

</details>
