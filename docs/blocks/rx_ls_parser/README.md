# `rx_ls_parser`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv)（644 行）。上層：[`HOLOLINK_top`](../README.md)（`u_rx_ls_parser`）。行為說明見 [rx_ls_parser](../../modules/rx_ls_parser.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_axis_*"])
  in2(["其他"])
  lg_logic{{"本層邏輯"}}
  n0[["u_inp_axis_arb<br/>axis_arb"]]
  n1[["u_arp_ping_pkt_proc<br/>arp_ping_pkt_proc"]]
  n2[["ecb_rdwr_ctrl_inst<br/>ecb_rdwr_ctrl"]]
  n3[["u_bootp<br/>bootp"]]
  n4[["u_evt_int<br/>ctrl_bus_evt_int"]]
  n5[["u_out_axis_arb<br/>axis_arb"]]
  n6[["u_axis_hdr<br/>axis_hdr"]]
  n7[["u_roce_icrc<br/>roce_icrc"]]
  n8[["u_axis_buffer<br/>axis_buffer"]]
  out13(["APB"])
  out14(["o_axis_*"])
  out15(["其他"])
  in0 -->|"APB"| n2
  in0 -->|"APB"| n4
  in1 -->|"axis"| n0
  in2 -.->|"i_dev_mac_addr"| n1
  in2 -.->|"10 條訊號"| n3
  in2 -.->|"i_evt_vec, i_ptp_hif"| n4
  in2 -.->|"header_be"| n6
  lg_logic -->|"axis"| out14
  n0 -->|"axis"| n1
  n0 -->|"axis"| n2
  n0 -->|"axis"| n3
  n1 -->|"axis"| n5
  n2 -.->|"host_ip_addr, pld_len"| lg_logic
  n2 -->|"axis"| n5
  n2 -->|"axis +1"| n6
  n2 -->|"APB"| out13
  n3 -.->|"host_ip_addr, pld_len"| lg_logic
  n3 -->|"axis"| n5
  n3 -.->|"header_be"| n6
  n3 -.->|"o_dev_ip_addr"| out15
  n4 -.->|"host_ip_addr, pld_len"| lg_logic
  n4 -->|"axis"| n5
  n4 -.->|"header_be"| n6
  n4 -->|"APB"| out13
  n5 -->|"axis +1"| n6
  n6 -->|"axis +1"| n7
  n7 -->|"axis"| n8
  n8 -->|"axis"| lg_logic
  n8 -->|"axis"| out14
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_inp_axis_arb` | `axis_arb` |  | [L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L145-L151) | [axis_arb](../lib/axis_arb.md) |
| `u_arp_ping_pkt_proc` | `arp_ping_pkt_proc` |  | [L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L178-L183) | [arp_ping_pkt_proc](arp_ping_pkt_proc.md) |
| `ecb_rdwr_ctrl_inst` | `ecb_rdwr_ctrl` |  | [L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L219-L224) | [ecb_rdwr_ctrl](ecb_rdwr_ctrl.md) |
| `u_bootp` | `bootp` |  | [L263](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L263-L269) | [bootp](bootp.md) |
| `u_evt_int` | `ctrl_bus_evt_int` |  | [L309](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L309-L314) | [ctrl_bus_evt_int](ctrl_bus_evt_int.md) |
| `u_out_axis_arb` | `axis_arb` |  | [L357](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L357-L363) | [axis_arb](../lib/axis_arb.md) |
| `u_axis_hdr` | `axis_hdr` |  | [L528](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L528-L532) | [axis_hdr](../lib/axis_hdr.md) |
| `u_roce_icrc` | `roce_icrc` |  | [L564](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L564-L567) | [roce_icrc](../lib/roce_icrc.md) |
| `u_axis_buffer` | `axis_buffer` |  | [L596](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L596-L602) | [axis_buffer](../lib/axis_buffer.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_roce_icrc` | `u_axis_buffer` | axis | `crc_axis_tdata`、`crc_axis_tkeep`、`crc_axis_tlast`、`crc_axis_tuser`、`crc_axis_tvalid` |
| `ecb_rdwr_ctrl_inst` | `u_axis_hdr` | axis +1 | `hdr_crc`、`header_be` |
| `u_bootp` | `u_axis_hdr` | header_be | `header_be` |
| `u_evt_int` | `u_axis_hdr` | header_be | `header_be` |
| `u_axis_hdr` | `u_roce_icrc` | axis +1 | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid`、`hdr_out_crc` |
| `ecb_rdwr_ctrl_inst` | `本層邏輯` | host_ip_addr, pld_len | `host_ip_addr`、`pld_len` |
| `u_bootp` | `本層邏輯` | host_ip_addr, pld_len | `host_ip_addr`、`pld_len` |
| `u_evt_int` | `本層邏輯` | host_ip_addr, pld_len | `host_ip_addr`、`pld_len` |
| `APB（輸入）` | `ecb_rdwr_ctrl_inst` | APB | `i_apb_m2s_ecb` |
| `APB（輸入）` | `u_evt_int` | APB | `i_apb_m2s_evt`、`i_apb_m2s_ram` |
| `i_axis_*（輸入）` | `u_inp_axis_arb` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `其他（輸入）` | `u_bootp` | 10 條訊號 | `i_backward_compat_rev`、`i_dev_mac_addr`、`i_eeprom_ip_addr`、`i_eeprom_ip_addr_vld`、`i_enum_data`、`i_hsb_stat`、`i_init_done`、`i_pkt_inc` …（共 10） |
| `其他（輸入）` | `u_axis_hdr` | header_be | `header_be` |
| `其他（輸入）` | `u_arp_ping_pkt_proc` | i_dev_mac_addr | `i_dev_mac_addr` |
| `其他（輸入）` | `u_evt_int` | i_evt_vec, i_ptp_hif | `i_evt_vec`、`i_ptp_hif` |
| `u_inp_axis_arb` | `u_arp_ping_pkt_proc` | axis | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid`、`lsi_axis_vlan` |
| `u_inp_axis_arb` | `ecb_rdwr_ctrl_inst` | axis | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid`、`lsi_axis_vlan` |
| `u_inp_axis_arb` | `u_bootp` | axis | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid` |
| `u_arp_ping_pkt_proc` | `u_out_axis_arb` | axis | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `ecb_rdwr_ctrl_inst` | `u_out_axis_arb` | axis | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `u_bootp` | `u_out_axis_arb` | axis | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `u_evt_int` | `u_out_axis_arb` | axis | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `ecb_rdwr_ctrl_inst` | `APB（輸出）` | APB | `o_apb_m2s_ecb` |
| `u_evt_int` | `APB（輸出）` | APB | `o_apb_m2s_evt` |
| `u_axis_buffer` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser` |
| `u_bootp` | `其他（輸出）` | o_dev_ip_addr | `o_dev_ip_addr` |
| `u_out_axis_arb` | `u_axis_hdr` | axis +1 | `hdr_crc`、`hdr_en`、`out_axis_tdata`、`out_axis_tkeep`、`out_axis_tlast`、`out_axis_tuser`、`w_out_axis_tvalid` |
| `u_axis_buffer` | `本層邏輯` | axis | `wout_axis_thost_idx`、`wout_axis_tvalid` |
| `本層邏輯` | `o_axis_*（輸出）` | axis | `o_axis_tvalid` |

</details>

## 本目錄的其他頁面

- [`arp_ping_pkt_proc`](arp_ping_pkt_proc.md)
- [`ecb_rdwr_ctrl`](ecb_rdwr_ctrl.md)
- [`bootp`](bootp.md)
- [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md)
- [`ctrl_bus_evt_fsm`](ctrl_bus_evt_fsm.md)
