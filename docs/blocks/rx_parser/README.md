# `rx_parser`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/rx_parser/rx_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)（866 行）。上層：[`HOLOLINK_top`](../README.md)（`rx_parser`）。行為說明見 [rx_parser](../../modules/rx_parser.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_axis_rx_*"])
  in2(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0[["u_reg_map<br/>s_apb_reg"]]
  n1["axis_to_hdr<br/>axis_to_vec"]
  n2["ipv4_buffer<br/>sc_fifo"]
  n3["fcs_buffer<br/>sc_fifo"]
  n4["hdr_buffer<br/>sc_fifo"]
  n5[["u_roce_ack<br/>roce_ack"]]
  class n5 cond
  n6[["u_axis_inp_buffer<br/>axis_buffer"]]
  n7[["u_vlan_remove<br/>axis_remove"]]
  class n7 cond
  n8[["u_axis_out_buffer<br/>axis_buffer"]]
  n9["u_ls_axis_reg<br/>axis_reg"]
  out14(["o_ack_axis_*"])
  out15(["o_btx_axis_*"])
  out16(["o_ls_axis_*"])
  out17(["o_ptp_axis_*"])
  out18(["o_stx_axis_*"])
  out19(["其他"])
  in0 -->|"APB"| n0
  in0 -->|"APB"| n5
  in1 -->|"axis"| n1
  in1 -->|"axis +1"| n3
  in1 -->|"axis"| n6
  in2 -.->|"i_dev_ip_addr, i_dev_mac_addr"| logic
  in2 -.->|"i_stx_ready"| n5
  logic -.->|"stat_reg"| n0
  logic -.->|"3 條訊號"| n2
  logic -.->|"hdr_rden"| n3
  logic -.->|"3 條訊號"| n4
  logic -->|"axis +4"| n5
  logic -->|"axis"| out18
  logic -.->|"o_ptp_sync_msg"| out19
  n0 -.->|"cfg_ack_ctrl"| n5
  n1 -.->|"5 條訊號"| n5
  n2 -.->|"ipv4_empty"| logic
  n2 -.->|"buf_axis_tvalid"| n7
  n2 -.->|"buf_rmv_axis_tvalid"| n8
  n3 -.->|"fcs_empty"| logic
  n3 -.->|"buf_axis_tvalid"| n7
  n3 -.->|"buf_rmv_axis_tvalid, ls_afull_iserr"| n8
  n4 -.->|"hdr_empty"| logic
  n5 -.->|"ack_empty"| logic
  n5 -.->|"buf_axis_tvalid"| n7
  n5 -.->|"buf_rmv_axis_tvalid"| n8
  n5 -->|"axis"| out14
  n7 -->|"axis"| n8
  n7 -->|"axis"| out15
  n7 -->|"axis"| out17
  n7 -->|"axis"| out18
  n8 -.->|"buf_rls_afull"| n3
  n8 -->|"axis"| n9
  n9 -->|"axis"| out16
  classDef cond stroke-dasharray: 5 5
```

連到多個 instance、沒有畫出的訊號：`buf_axis_tdata`（u_axis_inp_buffer → 5 個）、`buf_axis_tkeep`（u_axis_inp_buffer → 5 個）、`buf_axis_tlast`（u_axis_inp_buffer → 5 個）、`buf_rmv_axis_tuser`（u_vlan_remove → 5 個）、`hdr_dout`（hdr_buffer → 6 個）、`w_buf_axis_tvalid`（u_axis_inp_buffer → 5 個）。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L166-L172) | [s_apb_reg](../lib/s_apb_reg.md) |
| `axis_to_hdr` | `axis_to_vec` |  | [L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L216-L219) |  |
| `ipv4_buffer` | `sc_fifo` |  | [L381](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L381-L384) |  |
| `fcs_buffer` | `sc_fifo` |  | [L401](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L401-L404) |  |
| `hdr_buffer` | `sc_fifo` |  | [L567](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L567-L570) |  |
| `u_roce_ack` | `roce_ack` | if（ENABLE_ROCE_ACK） | [L601](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L601-L608) | [roce_ack](roce_ack.md) |
| `u_axis_inp_buffer` | `axis_buffer` |  | [L672](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L672-L679) | [axis_buffer](../lib/axis_buffer.md) |
| `u_vlan_remove` | `axis_remove` | else | [L746](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L746-L751) | [axis_remove](../lib/axis_remove.md) |
| `u_axis_out_buffer` | `axis_buffer` |  | [L785](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L785-L794) | [axis_buffer](../lib/axis_buffer.md) |
| `u_ls_axis_reg` | `axis_reg` |  | [L817](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L817-L819) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_roce_ack` | `本層邏輯` | ack_empty | `ack_empty` |
| `u_roce_ack` | `u_vlan_remove` | buf_axis_tvalid | `buf_axis_tvalid` |
| `u_roce_ack` | `u_axis_out_buffer` | buf_rmv_axis_tvalid | `buf_rmv_axis_tvalid` |
| `u_axis_out_buffer` | `fcs_buffer` | buf_rls_afull | `buf_rls_afull` |
| `u_vlan_remove` | `u_axis_out_buffer` | axis | `buf_rmv_axis_tdata`、`buf_rmv_axis_tkeep`、`buf_rmv_axis_tlast`、`buf_rmv_axis_tvalid` |
| `u_vlan_remove` | `o_btx_axis_*（輸出）` | axis | `o_btx_axis_tdata`、`o_btx_axis_tkeep`、`o_btx_axis_tlast`、`o_btx_axis_tvalid` |
| `u_vlan_remove` | `o_ptp_axis_*（輸出）` | axis | `o_ptp_axis_tdata`、`o_ptp_axis_tkeep`、`o_ptp_axis_tlast`、`o_ptp_axis_tvalid` |
| `u_vlan_remove` | `o_stx_axis_*（輸出）` | axis | `o_stx_axis_tdata`、`o_stx_axis_tkeep`、`o_stx_axis_tlast`、`o_stx_axis_tvalid` |
| `u_reg_map` | `u_roce_ack` | cfg_ack_ctrl | `cfg_ack_ctrl` |
| `fcs_buffer` | `本層邏輯` | fcs_empty | `fcs_empty` |
| `fcs_buffer` | `u_vlan_remove` | buf_axis_tvalid | `buf_axis_tvalid` |
| `fcs_buffer` | `u_axis_out_buffer` | buf_rmv_axis_tvalid, ls_afull_iserr | `buf_rmv_axis_tvalid`、`ls_afull_iserr` |
| `axis_to_hdr` | `u_roce_ack` | 5 條訊號 | `bth_hdr_i`、`eth_hdr_i`、`hdr_valid`、`ip_hdr_i`、`udp_hdr_i` |
| `hdr_buffer` | `本層邏輯` | hdr_empty | `hdr_empty` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `APB（輸入）` | `u_roce_ack` | APB | `i_apb_m2s_qp_ram` |
| `i_axis_rx_*（輸入）` | `axis_to_hdr` | axis | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `i_axis_rx_*（輸入）` | `u_axis_inp_buffer` | axis | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `i_axis_rx_*（輸入）` | `fcs_buffer` | axis +1 | `fcs_err_data`、`i_axis_rx_tlast`、`i_axis_rx_tvalid` |
| `其他（輸入）` | `本層邏輯` | i_dev_ip_addr, i_dev_mac_addr | `i_dev_ip_addr`、`i_dev_mac_addr` |
| `其他（輸入）` | `u_roce_ack` | i_stx_ready | `i_stx_ready` |
| `ipv4_buffer` | `本層邏輯` | ipv4_empty | `ipv4_empty` |
| `ipv4_buffer` | `u_vlan_remove` | buf_axis_tvalid | `buf_axis_tvalid` |
| `ipv4_buffer` | `u_axis_out_buffer` | buf_rmv_axis_tvalid | `buf_rmv_axis_tvalid` |
| `u_roce_ack` | `o_ack_axis_*（輸出）` | axis | `o_ack_axis_tdata`、`o_ack_axis_tkeep`、`o_ack_axis_tlast`、`o_ack_axis_tuser`、`o_ack_axis_tvalid` |
| `u_ls_axis_reg` | `o_ls_axis_*（輸出）` | axis | `o_ls_axis_tdata`、`o_ls_axis_tkeep`、`o_ls_axis_tlast`、`o_ls_axis_tuser`、`o_ls_axis_tvalid` |
| `u_axis_out_buffer` | `u_ls_axis_reg` | axis | `rls_axis_tdata`、`rls_axis_tkeep`、`rls_axis_tlast`、`rls_axis_tuser`、`rls_axis_tvalid` |
| `本層邏輯` | `u_roce_ack` | axis +4 | `ack_pkt_done`、`ack_pkt_is_err`、`hdr_rden`、`is_stx`、`r_is_vlan`、`r_vlan_tci` |
| `本層邏輯` | `hdr_buffer` | 3 條訊號 | `hdr_din`、`hdr_rden`、`proc_pipeline` |
| `本層邏輯` | `ipv4_buffer` | 3 條訊號 | `hdr_rden`、`parser_ipv4_chksum_iserr`、`proc_pipeline` |
| `本層邏輯` | `fcs_buffer` | hdr_rden | `hdr_rden` |
| `本層邏輯` | `其他（輸出）` | o_ptp_sync_msg | `o_ptp_sync_msg` |
| `本層邏輯` | `o_stx_axis_*（輸出）` | axis | `o_stx_axis_tuser` |
| `本層邏輯` | `u_reg_map` | stat_reg | `stat_reg` |

</details>

## 本目錄的其他頁面

- [`roce_ack`](roce_ack.md)
