# `packetizer_top`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv)（601 行）。上層：[`HOLOLINK_top`](../README.md)（`packetizer_top_inst`）。行為說明見 [packetizer](../../modules/packetizer.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_axis_*"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0[["u_reg_map<br/>s_apb_reg"]]
  n1["u_wr_en_sync<br/>data_sync"]
  n2[["u_sof_sync<br/>pulse_sync"]]
  n3[["u_eof_sync<br/>pulse_sync"]]
  n4[["packetizer_static_inst<br/>packetizer_static"]]
  class n4 cond
  n5[["packetizer_inst<br/>packetizer"]]
  class n5 cond
  n6[["bypass_vp<br/>virtual_port ×N"]]
  class n6 cond
  out10(["o_axis_*"])
  out11(["其他"])
  in0 -->|"APB"| n0
  in1 -->|"axis"| logic
  in1 -.->|"sif_sof"| n2
  logic -.->|"stat_reg"| n0
  logic -.->|"wr_en_r"| n1
  logic -->|"axis +5"| n4
  logic -->|"axis +5"| n5
  logic -->|"axis +2"| n6
  n0 -.->|"duplicate, static_pattern_select"| n4
  n0 -.->|"duplicate, wr_data"| n5
  n0 -.->|"dvalid_vp"| n6
  n1 -.->|"wr_en_fall"| n5
  n2 -.->|"o_sof"| out11
  n3 -.->|"out_is_last_sync"| logic
  n4 -.->|"6 條訊號"| logic
  n4 -.->|"out_is_last"| n3
  n4 -->|"axis"| out10
  n5 -.->|"w_vp_almost_full, w_vp_is_empty"| logic
  n5 -.->|"out_is_last"| n3
  n5 -->|"axis"| out10
  n6 -.->|"w_vp_almost_full, w_vp_is_empty"| logic
  n6 -.->|"out_is_last"| n3
  n6 -->|"axis"| out10
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L86-L90) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_wr_en_sync` | `data_sync` |  | [L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L155-L159) |  |
| `u_sof_sync` | `pulse_sync` |  | [L224](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L224) | [pulse_sync](../lib/pulse_sync.md) |
| `u_eof_sync` | `pulse_sync` |  | [L233](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L233) | [pulse_sync](../lib/pulse_sync.md) |
| `packetizer_static_inst` | `packetizer_static` | if `gen_static_pack_inst`（PACKETIZER_ENABLE == 2） | [L483](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L483-L489) | [packetizer_static](packetizer_static.md) |
| `packetizer_inst` | `packetizer` | if `gen_pack_inst`（PACKETIZER_ENABLE） | [L518](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L518-L531) | [packetizer](packetizer.md) |
| `bypass_vp` | `virtual_port` | else `gen_bypass_vp`；for（j<VP_COUNT） | [L559](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L559-L566) | [virtual_port](virtual_port.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_map` | `packetizer_static_inst` | duplicate, static_pattern_select | `duplicate`、`static_pattern_select` |
| `u_reg_map` | `packetizer_inst` | duplicate, wr_data | `duplicate`、`wr_data` |
| `u_reg_map` | `bypass_vp` | dvalid_vp | `dvalid_vp` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `本層邏輯` | axis | `i_axis_tdata`、`i_axis_tlast`、`i_axis_tuser` |
| `i_axis_*（輸入）` | `u_sof_sync` | sif_sof | `sif_sof` |
| `packetizer_static_inst` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `packetizer_inst` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `bypass_vp` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `packetizer_static_inst` | `u_eof_sync` | out_is_last | `out_is_last` |
| `packetizer_inst` | `u_eof_sync` | out_is_last | `out_is_last` |
| `bypass_vp` | `u_eof_sync` | out_is_last | `out_is_last` |
| `u_eof_sync` | `本層邏輯` | out_is_last_sync | `out_is_last_sync` |
| `u_sof_sync` | `其他（輸出）` | o_sof | `o_sof` |
| `packetizer_static_inst` | `本層邏輯` | 6 條訊號 | `static_pattern_latency`、`static_pattern_ld_arr`、`static_pattern_max_addr`、`static_pattern_supported`、`w_vp_almost_full`、`w_vp_is_empty` |
| `packetizer_inst` | `本層邏輯` | w_vp_almost_full, w_vp_is_empty | `w_vp_almost_full`、`w_vp_is_empty` |
| `bypass_vp` | `本層邏輯` | w_vp_almost_full, w_vp_is_empty | `w_vp_almost_full`、`w_vp_is_empty` |
| `u_wr_en_sync` | `packetizer_inst` | wr_en_fall | `wr_en_fall` |
| `本層邏輯` | `packetizer_static_inst` | axis +5 | `PACK_IDLE`、`pack_din`、`pack_dvalid`、`pack_stall`、`pack_tlast`、`pack_tuser`、`pack_wait`、`ram_rd_addr` …（共 9） |
| `本層邏輯` | `packetizer_inst` | axis +5 | `PACK_IDLE`、`pack_din`、`pack_dvalid`、`pack_stall`、`pack_tlast`、`pack_tuser`、`pack_wait`、`ram_addr` …（共 9） |
| `本層邏輯` | `bypass_vp` | axis +2 | `pack_din`、`pack_dvalid`、`pack_tlast` |
| `本層邏輯` | `u_reg_map` | stat_reg | `stat_reg` |
| `本層邏輯` | `u_wr_en_sync` | wr_en_r | `wr_en_r` |

</details>

## 本目錄的其他頁面

- [`packetizer_static`](packetizer_static.md)
- [`virtual_port`](virtual_port.md)
- [`packetizer`](packetizer.md)
