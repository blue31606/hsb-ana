# `eth_pkt`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv)（385 行）。上層：[`HOLOLINK_top`](../README.md)（`u_eth_pkt`）。行為說明見 [eth_pkt](../../modules/eth_pkt.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_axis_*"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0[["u_reg_map<br/>s_apb_reg"]]
  n1[["u_data_cmd_arb<br/>axis_arb"]]
  n2["u_arb_axis_reg<br/>axis_reg"]
  n3["u_vlan_add<br/>axis_insert"]
  class n3 cond
  n4["u_ins_axis_reg<br/>axis_reg"]
  class n4 cond
  out8(["o_axis_*"])
  out9(["其他"])
  in0 -->|"APB"| n0
  in1 -->|"axis"| n1
  logic -.->|"stat_reg"| n0
  logic -.->|"o_pkt_inc, o_ptp_val"| out9
  n0 -.->|"ctrl_reg"| logic
  n1 -->|"axis"| n2
  n2 -->|"axis +2"| n3
  n2 -->|"axis"| n4
  n2 -->|"axis"| out8
  n2 -.->|"o_del_req_val"| out9
  n3 -->|"axis"| n4
  n4 -->|"axis"| out8
  n4 -.->|"o_del_req_val"| out9
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L59-L64) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_data_cmd_arb` | `axis_arb` |  | [L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L111-L117) | [axis_arb](../lib/axis_arb.md) |
| `u_arb_axis_reg` | `axis_reg` |  | [L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L218-L220) |  |
| `u_vlan_add` | `axis_insert` | else | [L258](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L258-L262) |  |
| `u_ins_axis_reg` | `axis_reg` | else | [L281](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L281-L283) |  |
| `assert_input_axis` | `axis_checker` | `ifdef ASSERT_ON`；for（i < N_INPT）；assertion，不畫 | [L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L322-L334) |  |
| `assert_output_axis` | `axis_checker` | `ifdef ASSERT_ON`；assertion，不畫 | [L357](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L357-L369) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_data_cmd_arb` | `u_arb_axis_reg` | axis | `arb_axis_tdata`、`arb_axis_tkeep`、`arb_axis_tlast`、`arb_axis_tuser`、`arb_axis_tvalid`、`arb_idx` |
| `u_arb_axis_reg` | `u_ins_axis_reg` | axis | `arb_pipe` |
| `u_arb_axis_reg` | `其他（輸出）` | o_del_req_val | `o_del_req_val` |
| `u_ins_axis_reg` | `其他（輸出）` | o_del_req_val | `o_del_req_val` |
| `u_reg_map` | `本層邏輯` | ctrl_reg | `ctrl_reg` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_data_cmd_arb` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid_mux` |
| `u_vlan_add` | `u_ins_axis_reg` | axis | `ins_axis_tdata`、`ins_axis_tkeep`、`ins_axis_tlast`、`ins_axis_tvalid` |
| `u_ins_axis_reg` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `u_arb_axis_reg` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_arb_axis_reg` | `u_vlan_add` | axis +2 | `ins_vlan`、`reg_axis_tdata`、`reg_axis_tkeep`、`reg_axis_tlast`、`reg_axis_tvalid`、`vlan_tag_be` |
| `本層邏輯` | `其他（輸出）` | o_pkt_inc, o_ptp_val | `o_pkt_inc`、`o_ptp_val` |
| `本層邏輯` | `u_reg_map` | stat_reg | `stat_reg` |

</details>
