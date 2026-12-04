# `axis_arb`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv)（169 行）。上層：[`eth_pkt`](../eth_pkt/README.md)（`u_data_cmd_arb`）、[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_inp_axis_arb`、`u_out_axis_arb`）。行為說明見 [lib](../../modules/lib.md)。

```mermaid
flowchart LR
  in0(["i_axis_*"])
  lg_logic{{"本層邏輯"}}
  n3["u_in_axis_reg<br/>axis_reg"]
  subgraph sg0["× N_INPT"]
    subgraph sg1["if REG[i]"]
      n0["u_in_axis_reg<br/>axis_reg"]
    end
  end
  subgraph sg2["if ARB_TYPE == #quot; #quot;"]
    n1["axis_arb<br/>rrarb"]
  end
  subgraph sg3["else"]
    n2["axis_arb<br/>priority_arb"]
  end
  out6(["o_axis_*"])
  out7(["其他"])
  in0 -->|"axis"| n0
  in0 -->|"axis"| n1
  in0 -->|"axis"| n2
  in0 -->|"axis"| n3
  lg_logic -.->|"pkt_active"| n1
  lg_logic -.->|"pkt_active"| n2
  n0 -->|"axis"| n1
  n0 -->|"axis"| n2
  n0 -->|"axis"| n3
  n1 -.->|"gnt_idx"| n3
  n3 -->|"axis"| out6
  n3 -->|"axis"| out7
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_in_axis_reg` | `axis_reg` | for（i<N_INPT）；if（REG[i]） | [L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L62-L65) |  |
| `axis_arb` | `rrarb` | if（ARB_TYPE == " "） | [L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L116-L119) |  |
| `axis_arb` | `priority_arb` | else | [L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L129-L132) |  |
| `u_in_axis_reg` | `axis_reg` |  | [L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L155-L157) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_in_axis_reg` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `axis_arb` | `u_in_axis_reg` | gnt_idx | `gnt_idx` |
| `i_axis_*（輸入）` | `u_in_axis_reg` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `i_axis_*（輸入）` | `u_in_axis_reg` | axis | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |
| `i_axis_*（輸入）` | `axis_arb` | axis | `r_axis_tvalid` |
| `i_axis_*（輸入）` | `axis_arb` | axis | `r_axis_tvalid` |
| `u_in_axis_reg` | `其他（輸出）` | axis | `o_axis_idx` |
| `u_in_axis_reg` | `u_in_axis_reg` | axis | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |
| `u_in_axis_reg` | `axis_arb` | axis | `r_axis_tvalid` |
| `u_in_axis_reg` | `axis_arb` | axis | `r_axis_tvalid` |
| `本層邏輯` | `axis_arb` | pkt_active | `pkt_active` |
| `本層邏輯` | `axis_arb` | pkt_active | `pkt_active` |

</details>
