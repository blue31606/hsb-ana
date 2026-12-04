# `dp_pkt_hdr`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv)（253 行）。上層：[`dp_pkt_top`](README.md)（`hdr_formation`）。行為說明見 [dp_pkt_top](../../modules/dp_pkt_top.md)。

```mermaid
flowchart LR
  in0(["i_*"])
  in1(["其他"])
  lg_logic{{"本層邏輯"}}
  n0["u_axis_reg<br/>axis_reg"]
  out4(["o_axis_*"])
  out5(["其他"])
  in0 -->|"axis"| lg_logic
  in1 -.->|"6 條訊號"| lg_logic
  lg_logic -->|"axis"| n0
  n0 -->|"axis"| out4
  n0 -.->|"o_busy"| out5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_axis_reg` | `axis_reg` |  | [L236](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L236-L239) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | 6 條訊號 | `i_coe_header`、`i_header_type`、`i_metadata`、`i_roce_header`、`i_trigger`、`i_wr_imm` |
| `i_*（輸入）` | `本層邏輯` | axis | `i_tuser` |
| `u_axis_reg` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_axis_reg` | `其他（輸出）` | o_busy | `o_busy` |
| `本層邏輯` | `u_axis_reg` | axis | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |

</details>
