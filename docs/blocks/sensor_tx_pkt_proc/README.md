# `sensor_tx_pkt_proc`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv)（149 行）。上層：[`HOLOLINK_top`](../README.md)（`u_sensor_tx_pkt_proc`）。行為說明見 [sensor_tx_pkt_proc](../../modules/sensor_tx_pkt_proc.md)。

整個 HSB 一份。每個 host 埠去掉 54 byte header 與 4 byte ICRC，再依 BTH dest QP[8:1] 分給對應的 SIF TX。

```mermaid
flowchart LR
  in0(["i_axis_*"])
  in1(["其他"])
  lg_logic{{"demux<br/>QP[8:1] == i + 1"}}
  subgraph sg0["每個 host 埠 × NUM_HOST"]
    n0["stx_axis_drop<br/>axis_drop"]
    n1["stx_axis_drop_tail<br/>axis_drop_tail"]
  end
  out5(["o_axis_*"])
  in0 -->|"axis"| n0
  in1 -.->|"i_dest_info"| n0
  lg_logic -->|"axis"| out5
  n0 -->|"axis"| n1
  n1 -->|"axis"| lg_logic
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `stx_axis_drop` | `axis_drop` | for `gen_stx_pre_proc`（k<NUM_HOST） | [L77](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L77-L81) |  |
| `stx_axis_drop_tail` | `axis_drop_tail` | for `gen_stx_pre_proc`（k<NUM_HOST） | [L99](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L99-L103) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `stx_axis_drop` | `stx_axis_drop_tail` | axis | `drp_axis_tdata`、`drp_axis_tkeep`、`drp_axis_tlast`、`drp_axis_tuser`、`drp_axis_tvalid` |
| `i_axis_*（輸入）` | `stx_axis_drop` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tvalid` |
| `其他（輸入）` | `stx_axis_drop` | i_dest_info | `i_dest_info` |
| `stx_axis_drop_tail` | `demux` | axis | `raw_axis_tdata`、`raw_axis_tkeep`、`raw_axis_tlast`、`raw_axis_tuser`、`raw_axis_tvalid` |
| `demux` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |

</details>
