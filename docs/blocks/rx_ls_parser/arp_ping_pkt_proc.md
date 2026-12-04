# `arp_ping_pkt_proc`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv)（280 行）。上層：[`rx_ls_parser`](README.md)（`u_arp_ping_pkt_proc`）。行為說明見 [rx_ls_parser](../../modules/rx_ls_parser.md)。

```mermaid
flowchart LR
  in0(["i_arp_axis_*"])
  in1(["i_axis_*"])
  in2(["i_lpb_axis_*"])
  in3(["i_ping_axis_*"])
  in4(["其他"])
  lg_logic{{"本層邏輯"}}
  n0["u_axis_in_reg<br/>axis_reg"]
  n1["axis_to_ciaddr<br/>axis_to_vec"]
  n2["hdr_to_axis<br/>vec_to_axis"]
  n3["u_axis_reg<br/>axis_reg"]
  out10(["o_axis_*"])
  in0 -->|"axis"| n0
  in1 -->|"axis"| n0
  in2 -->|"axis"| n0
  in3 -->|"axis"| n0
  in4 -.->|"i_dev_mac_addr"| lg_logic
  n0 -->|"axis"| lg_logic
  n0 -->|"axis +1"| n1
  n0 -.->|"hdr_out_array"| n2
  n0 -->|"axis"| n3
  n1 -.->|"hdr_out_array, hdr_valid"| n2
  n2 -->|"axis"| lg_logic
  n2 -.->|"hdr_done"| n1
  n2 -->|"axis"| n3
  n3 -.->|"hdr_done"| n1
  n3 -->|"axis"| out10
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_axis_in_reg` | `axis_reg` |  | [L72](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L72-L74) |  |
| `axis_to_ciaddr` | `axis_to_vec` |  | [L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L111-L114) |  |
| `hdr_to_axis` | `vec_to_axis` |  | [L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L210-L214) |  |
| `u_axis_reg` | `axis_reg` |  | [L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L264-L266) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_to_ciaddr` | `hdr_to_axis` | hdr_out_array, hdr_valid | `hdr_out_array`、`hdr_valid` |
| `hdr_to_axis` | `u_axis_reg` | axis | `w_axis_tdata`、`w_axis_tkeep`、`w_axis_tlast`、`w_axis_tvalid` |
| `hdr_to_axis` | `axis_to_ciaddr` | hdr_done | `hdr_done` |
| `hdr_to_axis` | `本層邏輯` | axis | `hdr_axis_tuser` |
| `i_arp_axis_*（輸入）` | `u_axis_in_reg` | axis | `i_arp_axis_tvalid`、`inp_tvalid` |
| `i_axis_*（輸入）` | `u_axis_in_reg` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser` |
| `其他（輸入）` | `本層邏輯` | i_dev_mac_addr | `i_dev_mac_addr` |
| `i_lpb_axis_*（輸入）` | `u_axis_in_reg` | axis | `i_lpb_axis_tvalid`、`inp_tvalid` |
| `i_ping_axis_*（輸入）` | `u_axis_in_reg` | axis | `i_ping_axis_tvalid`、`inp_tvalid` |
| `u_axis_in_reg` | `本層邏輯` | axis | `in_arp_axis_tvalid` |
| `u_axis_in_reg` | `axis_to_ciaddr` | axis +1 | `hdr_done`、`in_axis_tdata`、`in_axis_tkeep`、`in_axis_tlast`、`in_axis_tvalid` |
| `u_axis_in_reg` | `u_axis_reg` | axis | `w_axis_tdata`、`w_axis_tkeep`、`w_axis_tlast`、`w_axis_tuser`、`w_axis_tvalid` |
| `u_axis_in_reg` | `hdr_to_axis` | hdr_out_array | `hdr_out_array` |
| `u_axis_reg` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_axis_reg` | `axis_to_ciaddr` | hdr_done | `hdr_done` |

</details>
