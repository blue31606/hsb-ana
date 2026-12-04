# `packetizer`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv)（280 行）。上層：[`packetizer_top`](README.md)（`packetizer_inst`）。行為說明見 [packetizer](../../modules/packetizer.md)。

programmable 模式（`PACKETIZER_ENABLE = 1`）的資料路徑。輸入先存進 `NUM_CYCLES` 拍的歷史，每個歷史拍各有一個 `sort_inst`（odd_even_gen）做位元置換，交換點由設定 RAM 的 SORT 組控制；cycle select 從各拍的排序結果取值，再依 VP RAM 的 select / commit 寫進 `vp_inst`。設定 RAM 依序是 CLEAR、SORT、VP 三組。

```mermaid
flowchart LR
  in0(["din_*"])
  in1(["其他"])
  lg_hist{{"輸入歷史 din_pipe<br/>NUM_CYCLES 拍"}}
  lg_ram{{"設定 RAM<br/>CLEAR・SORT・VP"}}
  subgraph sg0["if SORT_ENABLE == 1"]
    subgraph sg1["每個歷史拍一個 × NUM_CYCLES"]
      n0["sort_inst<br/>odd_even_gen"]
    end
  end
  subgraph sg2["每個 VP × VP_COUNT"]
    n1[["vp_inst<br/>virtual_port"]]
  end
  out6(["o_axis_*"])
  out7(["其他"])
  in0 -->|"axis"| lg_hist
  in1 -.->|"4 條訊號"| lg_hist
  in1 -.->|"3 條訊號"| lg_ram
  in1 -.->|"vp_ctrl"| n1
  lg_hist -.->|"sort_din, tuser_pipe"| n0
  lg_hist -->|"axis +1"| n1
  lg_ram -.->|"sort_sel"| n0
  n0 -.->|"sort_dout"| n1
  n1 -->|"axis"| out6
  n1 -.->|"vp_almost_full, vp_is_empty"| out7
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `sort_inst` | `odd_even_gen` | if（SORT_ENABLE == 1）；for `sort_inst_gen`（k1<NUM_CYCLES） | [L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L196-L203) |  |
| `vp_inst` | `virtual_port` | for `VP`（i<VP_COUNT） | [L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L249-L257) | [virtual_port](virtual_port.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `輸入歷史 din_pipe` | 4 條訊號 | `din`、`din_stall`、`din_valid`、`din_wait` |
| `其他（輸入）` | `設定 RAM` | 3 條訊號 | `ram_addr`、`ram_wr`、`ram_wr_data` |
| `din_*（輸入）` | `輸入歷史 din_pipe` | axis | `din_tlast`、`din_tuser` |
| `其他（輸入）` | `vp_inst` | vp_ctrl | `vp_ctrl` |
| `vp_inst` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `sort_inst` | `vp_inst` | sort_dout | `sort_dout` |
| `vp_inst` | `其他（輸出）` | vp_almost_full, vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `輸入歷史 din_pipe` | `vp_inst` | axis +1 | `din_tlast_pipe`、`din_valid_pipe` |
| `輸入歷史 din_pipe` | `sort_inst` | sort_din, tuser_pipe | `sort_din`、`tuser_pipe` |
| `設定 RAM` | `sort_inst` | sort_sel | `sort_sel` |

</details>
