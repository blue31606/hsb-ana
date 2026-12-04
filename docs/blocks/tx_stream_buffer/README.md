# `tx_stream_buffer`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv)（353 行）。上層：[`HOLOLINK_top`](../README.md)（`u_tx_stream_buffer`）。行為說明見 [tx_stream_buffer](../../modules/tx_stream_buffer.md)。

每個 SIF TX 一份。`u_axis_tx_buffer` 是雙時脈 FIFO（HIF → SIF），本層邏輯依寫入端水位判斷 almost full / almost empty：第一次到 almost full 時設 `afull_seen` 開始輸出（預填），並以遲滯產生 pause 請求。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_axis_*"])
  lg_logic{{"門檻・預填・pause 遲滯<br/>afull_seen"}}
  n0[["u_sensor_tx_data_regs<br/>s_apb_reg"]]
  n1["u_afull_seen_sync<br/>data_sync"]
  n2[["u_axis_tx_buffer<br/>axis_buffer_tx"]]
  n3["u_dbg_en_sync<br/>data_sync"]
  out7(["o_axis_*"])
  out8(["其他"])
  in0 -->|"APB"| n0
  in1 -->|"axis"| n2
  lg_logic -.->|"stat_reg"| n0
  lg_logic -.->|"afull_seen"| n1
  lg_logic -.->|"o_stx_is_ready"| out8
  n0 -.->|"dbg_ena_output"| n3
  n0 -.->|"o_eth_pause, o_pause_quanta"| out8
  n1 -.->|"axis_buffer_tx_tready"| n2
  n1 -.->|"o_axis_tvalid"| out7
  n2 -.->|"buffer_count"| lg_logic
  n2 -->|"axis"| out7
  n3 -.->|"axis_buffer_tx_tready"| n2
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_sensor_tx_data_regs` | `s_apb_reg` |  | [L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L118-L121) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_afull_seen_sync` | `data_sync` |  | [L134](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L134-L139) |  |
| `u_axis_tx_buffer` | `axis_buffer_tx` |  | [L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L150-L156) | [axis_buffer_tx](axis_buffer_tx.md) |
| `u_dbg_en_sync` | `data_sync` |  | [L328](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L328-L330) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_afull_seen_sync` | `o_axis_*（輸出）` | o_axis_tvalid | `o_axis_tvalid` |
| `u_axis_tx_buffer` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_axis_tx_buffer` | `門檻・預填・pause 遲滯` | buffer_count | `buffer_count` |
| `u_sensor_tx_data_regs` | `u_dbg_en_sync` | dbg_ena_output | `dbg_ena_output` |
| `u_sensor_tx_data_regs` | `其他（輸出）` | o_eth_pause, o_pause_quanta | `o_eth_pause`、`o_pause_quanta` |
| `APB（輸入）` | `u_sensor_tx_data_regs` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_axis_tx_buffer` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `門檻・預填・pause 遲滯` | `u_afull_seen_sync` | afull_seen | `afull_seen` |
| `門檻・預填・pause 遲滯` | `其他（輸出）` | o_stx_is_ready | `o_stx_is_ready` |
| `門檻・預填・pause 遲滯` | `u_sensor_tx_data_regs` | stat_reg | `stat_reg` |
| `u_afull_seen_sync` | `u_axis_tx_buffer` | axis_buffer_tx_tready | `axis_buffer_tx_tready` |
| `u_dbg_en_sync` | `u_axis_tx_buffer` | axis_buffer_tx_tready | `axis_buffer_tx_tready` |

</details>

## 本目錄的其他頁面

- [`axis_buffer_tx`](axis_buffer_tx.md)
