# `roce_icrc`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/roce/roce_icrc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv)（364 行）。上層：[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_roce_icrc`）、[`roce_ack`](../rx_parser/roce_ack.md)（`u_roce_icrc`）、[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_roce_icrc`）。行為說明見 [roce](../../modules/roce.md)。

```mermaid
flowchart LR
  in0(["i_axis_rx_*"])
  in1(["其他"])
  lg_logic{{"本層邏輯"}}
  n0["axis_drop_hdr<br/>axis_drop"]
  n1["axis_mask_data<br/>axis_mask"]
  n2["u_axis_reg_crc<br/>axis_reg"]
  n4["crc_buffer<br/>reg_fifo"]
  n6["axis_append_ftr<br/>axis_ftr"]
  subgraph sg0["crc_tkeep_loop × W_KEEP"]
    n3["eth_crc_inst<br/>lfsr_hc"]
  end
  subgraph sg1["× 4"]
    n5["u_axis_reg_ftr<br/>axis_reg"]
  end
  out10(["o_axis_tx_*"])
  in0 -->|"axis"| n0
  in0 -->|"axis"| n5
  in0 -->|"axis"| n6
  in1 -.->|"drp_valid"| n0
  in1 -.->|"del_crc_en"| n5
  in1 -.->|"del_crc_en"| n6
  lg_logic -.->|"mask"| n1
  lg_logic -.->|"crc_s"| n3
  lg_logic -.->|"3 條訊號"| n4
  n0 -->|"axis"| n1
  n1 -->|"axis"| n2
  n2 -->|"axis"| lg_logic
  n2 -->|"axis"| n3
  n3 -.->|"crc_next"| lg_logic
  n4 -.->|"fcs_cmb_r, fcs_cmb_valid_r"| n6
  n5 -.->|"drp_valid"| n0
  n5 -->|"axis +1"| n6
  n6 -.->|"drp_valid"| n0
  n6 -->|"axis"| out10
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `axis_drop_hdr` | `axis_drop` |  | [L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L84-L87) |  |
| `axis_mask_data` | `axis_mask` |  | [L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L119-L123) |  |
| `u_axis_reg_crc` | `axis_reg` |  | [L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L142-L144) |  |
| `eth_crc_inst` | `lfsr_hc` | for `crc_tkeep_loop`（i<W_KEEP） | [L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L189-L191) |  |
| `crc_buffer` | `reg_fifo` |  | [L248](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L248-L251) |  |
| `u_axis_reg_ftr` | `axis_reg` | for（i<4） | [L315](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L315-L318) |  |
| `axis_append_ftr` | `axis_ftr` |  | [L340](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L340-L344) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `eth_crc_inst` | `本層邏輯` | crc_next | `crc_next` |
| `u_axis_reg_ftr` | `axis_append_ftr` | axis +1 | `del_axis_tdata`、`del_axis_tkeep`、`del_axis_tlast`、`del_axis_tuser`、`del_axis_tvalid`、`del_crc_en` |
| `axis_drop_hdr` | `axis_mask_data` | axis | `drp_axis_tdata`、`drp_axis_tkeep`、`drp_axis_tlast`、`drp_axis_tuser`、`drp_axis_tvalid` |
| `crc_buffer` | `axis_append_ftr` | fcs_cmb_r, fcs_cmb_valid_r | `fcs_cmb_r`、`fcs_cmb_valid_r` |
| `i_axis_rx_*（輸入）` | `u_axis_reg_ftr` | axis | `del_axis_tdata`、`del_axis_tkeep`、`del_axis_tlast`、`del_axis_tuser`、`del_axis_tvalid` |
| `i_axis_rx_*（輸入）` | `axis_append_ftr` | axis | `del_axis_tdata`、`del_axis_tkeep`、`del_axis_tlast`、`del_axis_tuser`、`del_axis_tvalid` |
| `i_axis_rx_*（輸入）` | `axis_drop_hdr` | axis | `drp_valid`、`i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast` |
| `其他（輸入）` | `u_axis_reg_ftr` | del_crc_en | `del_crc_en` |
| `其他（輸入）` | `axis_append_ftr` | del_crc_en | `del_crc_en` |
| `其他（輸入）` | `axis_drop_hdr` | drp_valid | `drp_valid` |
| `axis_mask_data` | `u_axis_reg_crc` | axis | `msk_axis_tdata`、`msk_axis_tkeep`、`msk_axis_tlast`、`msk_axis_tuser`、`msk_axis_tvalid` |
| `u_axis_reg_crc` | `eth_crc_inst` | axis | `mskr_axis_tdata` |
| `u_axis_reg_crc` | `本層邏輯` | axis | `mskr_axis_tkeep`、`mskr_axis_tlast`、`mskr_axis_tuser`、`mskr_axis_tvalid` |
| `axis_append_ftr` | `o_axis_tx_*（輸出）` | axis | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `本層邏輯` | `eth_crc_inst` | crc_s | `crc_s` |
| `本層邏輯` | `crc_buffer` | 3 條訊號 | `fcs_w`、`fcs_w_valid`、`fifo_rden` |
| `本層邏輯` | `axis_mask_data` | mask | `mask` |
| `u_axis_reg_ftr` | `axis_drop_hdr` | drp_valid | `drp_valid` |
| `axis_append_ftr` | `axis_drop_hdr` | drp_valid | `drp_valid` |

</details>
