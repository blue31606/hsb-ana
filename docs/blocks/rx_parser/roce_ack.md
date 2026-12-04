# `roce_ack`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/roce/roce_ack.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv)（644 行）。上層：[`rx_parser`](README.md)（`u_roce_ack`）。行為說明見 [roce_ack](../../modules/roce_ack.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_vlan_*"])
  in2(["其他"])
  lg_logic{{"本層邏輯"}}
  n0["err_fifo<br/>sc_fifo"]
  n1["roce_ack_to_axis<br/>vec_to_axis"]
  n2[["u_host_qp_ram<br/>s_apb_ram"]]
  n3[["u_roce_icrc<br/>roce_icrc"]]
  n4[["u_axis_out_buffer<br/>axis_buffer"]]
  out9(["o_axis_*"])
  out10(["其他"])
  in0 -->|"APB"| n2
  in1 -->|"axis"| lg_logic
  in2 -.->|"7 條訊號"| lg_logic
  in2 -.->|"i_rd_en"| n0
  in2 -.->|"resp_valid"| n1
  in2 -.->|"host_qp_addr, host_qp_rd_en"| n2
  in2 -.->|"o_is_err"| out10
  lg_logic -.->|"pkt_err, pkt_err_wr"| n0
  lg_logic -->|"axis"| n1
  n0 -.->|"o_empty, o_is_err"| out10
  n1 -.->|"resp_busy"| lg_logic
  n1 -->|"axis"| n3
  n2 -.->|"host_qp_rd_valid"| lg_logic
  n2 -.->|"resp_data_be"| n1
  n3 -->|"axis"| n4
  n4 -->|"axis"| out9
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `err_fifo` | `sc_fifo` |  | [L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L411-L415) |  |
| `roce_ack_to_axis` | `vec_to_axis` |  | [L452](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L452-L456) |  |
| `u_host_qp_ram` | `s_apb_ram` |  | [L549](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L549-L553) | [s_apb_ram](../lib/s_apb_ram.md) |
| `u_roce_icrc` | `roce_icrc` |  | [L585](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L585-L588) | [roce_icrc](../lib/roce_icrc.md) |
| `u_axis_out_buffer` | `axis_buffer` |  | [L612](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L612-L620) | [axis_buffer](../lib/axis_buffer.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_roce_icrc` | `u_axis_out_buffer` | axis | `crc_tdata`、`crc_tkeep`、`crc_tlast`、`crc_tuser`、`crc_tvalid` |
| `u_host_qp_ram` | `roce_ack_to_axis` | resp_data_be | `resp_data_be` |
| `u_host_qp_ram` | `本層邏輯` | host_qp_rd_valid | `host_qp_rd_valid` |
| `APB（輸入）` | `u_host_qp_ram` | APB | `i_apb_m2s` |
| `其他（輸入）` | `u_host_qp_ram` | host_qp_addr, host_qp_rd_en | `host_qp_addr`、`host_qp_rd_en` |
| `其他（輸入）` | `其他（輸出）` | o_is_err | `o_is_err` |
| `其他（輸入）` | `roce_ack_to_axis` | resp_valid | `resp_valid` |
| `其他（輸入）` | `本層邏輯` | 7 條訊號 | `i_eth_hdr`、`i_ip_hdr`、`i_is_stx`、`i_pkt_done`、`i_pkt_is_err`、`i_stx_ready`、`i_udp_hdr` |
| `其他（輸入）` | `err_fifo` | i_rd_en | `i_rd_en` |
| `i_vlan_*（輸入）` | `本層邏輯` | axis | `i_vlan_tuser` |
| `err_fifo` | `其他（輸出）` | o_empty, o_is_err | `o_empty`、`o_is_err` |
| `u_axis_out_buffer` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `roce_ack_to_axis` | `本層邏輯` | resp_busy | `resp_busy` |
| `roce_ack_to_axis` | `u_roce_icrc` | axis | `resp_tdata`、`resp_tkeep`、`resp_tlast`、`resp_tuser`、`resp_tvalid` |
| `本層邏輯` | `err_fifo` | pkt_err, pkt_err_wr | `pkt_err`、`pkt_err_wr` |
| `本層邏輯` | `roce_ack_to_axis` | axis | `vlan_tuser_r` |

</details>
