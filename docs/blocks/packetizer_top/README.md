# `packetizer_top`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv)（601 行）。上層：[`HOLOLINK_top`](../README.md)（`packetizer_top_inst`）。行為說明見 [packetizer](../../modules/packetizer.md)。

`PACKETIZER_ENABLE`（每個 SIF 的合成參數）三選一：**2 = static**（`packetizer_static_inst`，合成時決定的固定 pattern，執行時用 `pack_scratch` 選）、**1 = programmable**（`packetizer_inst`，排序網路加設定 RAM，可做任意位元重排）、**0 = bypass**（`bypass_vp`，資料不重排直接寫 VP，只有 VP 0 或 `duplicate` 複製）。三種模式共用本層的輸入接收、SOF 偵測、背壓與排程 FSM；VP（`virtual_port`）在 static / programmable 時包在子模組裡，bypass 時直接在本層。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_axis_*"])
  lg_rx{{"輸入接收・SOF 偵測・背壓<br/>pkt_active・last_buf・pack_tready"}}
  lg_fsm{{"排程 FSM<br/>IDLE・WAIT・RUN・WAIT2・PATTERN・PAD"}}
  n0[["u_reg_map<br/>s_apb_reg"]]
  n1["u_wr_en_sync<br/>data_sync"]
  n2[["u_sof_sync<br/>pulse_sync"]]
  n3[["u_eof_sync<br/>pulse_sync"]]
  subgraph sg0["static：PACKETIZER_ENABLE = 2（固定 pattern 查表）"]
    n4[["packetizer_static_inst<br/>packetizer_static"]]
  end
  subgraph sg1["programmable：PACKETIZER_ENABLE = 1（排序網路＋設定 RAM）"]
    n5[["packetizer_inst<br/>packetizer"]]
  end
  subgraph sg2["bypass：PACKETIZER_ENABLE = 0（直接寫 VP）"]
    subgraph sg3["× VP_COUNT"]
      n6[["bypass_vp<br/>virtual_port"]]
    end
  end
  out11(["o_axis_*"])
  out12(["其他"])
  in0 -->|"APB"| n0
  in1 -->|"axis"| lg_rx
  in1 -.->|"sif_sof"| n2
  lg_fsm -.->|"stat_reg"| n0
  lg_fsm -.->|"wr_en_r"| n1
  lg_fsm -->|"axis +5"| n4
  lg_fsm -->|"axis +5"| n5
  lg_fsm -->|"axis +2"| n6
  n0 -.->|"duplicate, static_pattern_select"| n4
  n0 -.->|"duplicate, wr_data"| n5
  n0 -.->|"dvalid_vp"| n6
  n1 -.->|"wr_en_fall"| n5
  n2 -.->|"o_sof"| out12
  n3 -.->|"out_is_last_sync"| lg_rx
  n4 -.->|"4 條訊號"| lg_fsm
  n4 -.->|"w_vp_almost_full, w_vp_is_empty"| lg_rx
  n4 -.->|"out_is_last"| n3
  n4 -->|"axis"| out11
  n5 -.->|"w_vp_almost_full, w_vp_is_empty"| lg_rx
  n5 -.->|"out_is_last"| n3
  n5 -->|"axis"| out11
  n6 -.->|"w_vp_almost_full, w_vp_is_empty"| lg_rx
  n6 -.->|"out_is_last"| n3
  n6 -->|"axis"| out11
  lg_rx -->|"收到的 beat（buf_rd_val）"| lg_fsm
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
| `i_axis_*（輸入）` | `輸入接收・SOF 偵測・背壓` | axis | `i_axis_tdata`、`i_axis_tlast`、`i_axis_tuser` |
| `i_axis_*（輸入）` | `u_sof_sync` | sif_sof | `sif_sof` |
| `packetizer_static_inst` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `packetizer_inst` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `bypass_vp` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `packetizer_static_inst` | `u_eof_sync` | out_is_last | `out_is_last` |
| `packetizer_inst` | `u_eof_sync` | out_is_last | `out_is_last` |
| `bypass_vp` | `u_eof_sync` | out_is_last | `out_is_last` |
| `u_eof_sync` | `輸入接收・SOF 偵測・背壓` | out_is_last_sync | `out_is_last_sync` |
| `u_sof_sync` | `其他（輸出）` | o_sof | `o_sof` |
| `packetizer_static_inst` | `排程 FSM` | 4 條訊號 | `static_pattern_latency`、`static_pattern_ld_arr`、`static_pattern_max_addr`、`static_pattern_supported` |
| `packetizer_static_inst` | `輸入接收・SOF 偵測・背壓` | w_vp_almost_full, w_vp_is_empty | `w_vp_almost_full`、`w_vp_is_empty` |
| `packetizer_inst` | `輸入接收・SOF 偵測・背壓` | w_vp_almost_full, w_vp_is_empty | `w_vp_almost_full`、`w_vp_is_empty` |
| `bypass_vp` | `輸入接收・SOF 偵測・背壓` | w_vp_almost_full, w_vp_is_empty | `w_vp_almost_full`、`w_vp_is_empty` |
| `u_wr_en_sync` | `packetizer_inst` | wr_en_fall | `wr_en_fall` |
| `排程 FSM` | `packetizer_static_inst` | axis +5 | `PACK_IDLE`、`pack_din`、`pack_dvalid`、`pack_stall`、`pack_tlast`、`pack_tuser`、`pack_wait`、`ram_rd_addr` …（共 9） |
| `排程 FSM` | `packetizer_inst` | axis +5 | `PACK_IDLE`、`pack_din`、`pack_dvalid`、`pack_stall`、`pack_tlast`、`pack_tuser`、`pack_wait`、`ram_addr` …（共 9） |
| `排程 FSM` | `bypass_vp` | axis +2 | `pack_din`、`pack_dvalid`、`pack_tlast` |
| `排程 FSM` | `u_reg_map` | stat_reg | `stat_reg` |
| `排程 FSM` | `u_wr_en_sync` | wr_en_r | `wr_en_r` |

</details>

## 本目錄的其他頁面

- [`packetizer_static`](packetizer_static.md)
- [`virtual_port`](virtual_port.md)
- [`packetizer`](packetizer.md)
