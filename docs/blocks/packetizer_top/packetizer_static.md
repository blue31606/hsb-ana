# `packetizer_static`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer_static.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv)（255 行）。上層：[`packetizer_top`](README.md)（`packetizer_static_inst`）。

```mermaid
flowchart LR
  in0(["din_*"])
  in1(["其他"])
  lg_logic{{"本層邏輯"}}
  subgraph sg0["gen_vp × VP_COUNT"]
    n0[["u_vp<br/>virtual_port"]]
  end
  out4(["o_axis_*"])
  out5(["其他"])
  in0 -->|"axis"| lg_logic
  in1 -.->|"8 條訊號"| lg_logic
  lg_logic -->|"axis +3"| n0
  lg_logic -.->|"4 條訊號"| out5
  n0 -->|"axis"| out4
  n0 -.->|"vp_almost_full, vp_is_empty"| out5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_vp` | `virtual_port` | for `gen_vp`（vp_idx < VP_COUNT） | [L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L225-L232) | [virtual_port](virtual_port.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | 8 條訊號 | `din`、`din_bypass`、`din_stall`、`din_valid`、`din_wait`、`duplicate`、`pattern_cycle`、`pattern_select` |
| `din_*（輸入）` | `本層邏輯` | axis | `din_tlast` |
| `u_vp` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_vp` | `其他（輸出）` | vp_almost_full, vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `本層邏輯` | `u_vp` | axis +3 | `din_tlast_pipe`、`din_valid_pipe`、`sort_dout`、`vp_ctrl` |
| `本層邏輯` | `其他（輸出）` | 4 條訊號 | `pattern_latency`、`pattern_ld_arr`、`pattern_max_addr`、`pattern_supported` |

</details>
