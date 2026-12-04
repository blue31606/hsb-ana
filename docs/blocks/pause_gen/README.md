# `pause_gen`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/sensor_tx/pause_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv)（239 行）。上層：[`HOLOLINK_top`](../README.md)（`u_pause_gen`）。行為說明見 [tx_stream_buffer](../../modules/tx_stream_buffer.md)。

```mermaid
flowchart LR
  in0(["其他"])
  lg_logic{{"本層邏輯"}}
  n0["pause_to_axis<br/>vec_to_axis"]
  out3(["o_axis_*"])
  out4(["其他"])
  in0 -.->|"heartbeat"| lg_logic
  in0 -.->|"pause_pkt_be"| n0
  lg_logic -.->|"en_pause"| n0
  lg_logic -->|"axis"| out3
  n0 -->|"axis"| out3
  n0 -.->|"o_busy"| out4
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `pause_to_axis` | `vec_to_axis` |  | [L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L174-L178) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | heartbeat | `heartbeat` |
| `其他（輸入）` | `pause_to_axis` | pause_pkt_be | `pause_pkt_be` |
| `pause_to_axis` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `pause_to_axis` | `其他（輸出）` | o_busy | `o_busy` |
| `本層邏輯` | `pause_to_axis` | en_pause | `en_pause` |
| `本層邏輯` | `o_axis_*（輸出）` | axis | `o_axis_tuser` |

</details>
