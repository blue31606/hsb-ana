# `packetizer`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv)（280 行）。上層：[`packetizer_top`](README.md)（`packetizer_inst`）。行為說明見 [packetizer](../../modules/packetizer.md)。

```mermaid
flowchart LR
  in0(["din_*"])
  in1(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0["sort_inst<br/>odd_even_gen ×N"]
  class n0 cond
  n1[["vp_inst<br/>virtual_port ×N"]]
  out5(["o_axis_*"])
  out6(["其他"])
  in0 -->|"axis"| logic
  in1 -.->|"7 條訊號"| logic
  in1 -.->|"vp_ctrl"| n1
  logic -.->|"3 條訊號"| n0
  logic -->|"axis +1"| n1
  n0 -.->|"sort_dout"| n1
  n1 -->|"axis"| out5
  n1 -.->|"vp_almost_full, vp_is_empty"| out6
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `sort_inst` | `odd_even_gen` | if（SORT_ENABLE == 1）；for `sort_inst_gen`（k1<NUM_CYCLES） | [L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L196-L203) |  |
| `vp_inst` | `virtual_port` | for `VP`（i<VP_COUNT） | [L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L249-L257) | [virtual_port](virtual_port.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | 7 條訊號 | `din`、`din_stall`、`din_valid`、`din_wait`、`ram_addr`、`ram_wr`、`ram_wr_data` |
| `din_*（輸入）` | `本層邏輯` | axis | `din_tlast`、`din_tuser` |
| `其他（輸入）` | `vp_inst` | vp_ctrl | `vp_ctrl` |
| `vp_inst` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `sort_inst` | `vp_inst` | sort_dout | `sort_dout` |
| `vp_inst` | `其他（輸出）` | vp_almost_full, vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `本層邏輯` | `vp_inst` | axis +1 | `din_tlast_pipe`、`din_valid_pipe` |
| `本層邏輯` | `sort_inst` | 3 條訊號 | `sort_din`、`sort_sel`、`tuser_pipe` |

</details>
