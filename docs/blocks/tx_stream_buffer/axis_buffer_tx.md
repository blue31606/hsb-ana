# `axis_buffer_tx`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv)（373 行）。上層：[`tx_stream_buffer`](README.md)（`u_axis_tx_buffer`）。行為說明見 [tx_stream_buffer](../../modules/tx_stream_buffer.md)。

```mermaid
flowchart LR
  in0(["i_axis_rx_*"])
  lg_logic{{"本層邏輯"}}
  n0["u_axis_in_gearbox<br/>axis_gearbox"]
  n3[["u_pkt_cnt_sync<br/>pulse_sync"]]
  n4["u_axis_reg<br/>axis_reg"]
  n5["u_axis_out_gearbox<br/>axis_gearbox"]
  subgraph sg0["if DUAL_CLOCK == 1"]
    n1[["axis_buffer_cdc<br/>dc_fifo_stub"]]
  end
  subgraph sg1["if DUAL_CLOCK == 0"]
    n2["axis_buffer_sc<br/>sc_fifo"]
  end
  out8(["o_axis_tx_*"])
  out9(["其他"])
  in0 -->|"axis"| n0
  lg_logic -.->|"in_pkt_done"| n3
  lg_logic -->|"axis"| n5
  n0 -->|"axis"| lg_logic
  n0 -.->|"fifo_din, fifo_wren"| n1
  n0 -.->|"fifo_din, fifo_wren"| n2
  n1 -.->|"fifo_rden"| n2
  n1 -.->|"5 條訊號"| n4
  n1 -.->|"8 條訊號"| out9
  n2 -.->|"fifo_rden"| n1
  n2 -.->|"5 條訊號"| n4
  n2 -.->|"8 條訊號"| out9
  n3 -.->|"in_pkt_done_sync"| lg_logic
  n4 -->|"axis"| lg_logic
  n4 -->|"axis"| n5
  n5 -->|"axis"| out8
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_axis_in_gearbox` | `axis_gearbox` |  | [L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L104-L108) |  |
| `axis_buffer_cdc` | `dc_fifo_stub` | if（DUAL_CLOCK == 1） | [L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L158-L164) | [dc_fifo_stub](../lib/dc_fifo_stub.md) |
| `axis_buffer_sc` | `sc_fifo` | if（DUAL_CLOCK == 0） | [L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L187-L193) |  |
| `u_pkt_cnt_sync` | `pulse_sync` |  | [L280](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L280) | [pulse_sync](../lib/pulse_sync.md) |
| `u_axis_reg` | `axis_reg` |  | [L310](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L310-L313) |  |
| `u_axis_out_gearbox` | `axis_gearbox` |  | [L333](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L333-L337) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_buffer_cdc` | `其他（輸出）` | 8 條訊號 | `o_buffer_aempty`、`o_buffer_afull`、`o_buffer_empty`、`o_buffer_full`、`o_buffer_over`、`o_buffer_rdcnt`、`o_buffer_under`、`o_buffer_wrcnt` |
| `axis_buffer_sc` | `其他（輸出）` | 8 條訊號 | `o_buffer_aempty`、`o_buffer_afull`、`o_buffer_empty`、`o_buffer_full`、`o_buffer_over`、`o_buffer_rdcnt`、`o_buffer_under`、`o_buffer_wrcnt` |
| `axis_buffer_cdc` | `u_axis_reg` | 5 條訊號 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_sc` | `u_axis_reg` | 5 條訊號 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_cdc` | `axis_buffer_sc` | fifo_rden | `fifo_rden` |
| `axis_buffer_sc` | `axis_buffer_cdc` | fifo_rden | `fifo_rden` |
| `u_axis_in_gearbox` | `axis_buffer_cdc` | fifo_din, fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `axis_buffer_sc` | fifo_din, fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `本層邏輯` | axis | `gbx_axis_tkeep` |
| `i_axis_rx_*（輸入）` | `u_axis_in_gearbox` | axis | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `u_pkt_cnt_sync` | `本層邏輯` | in_pkt_done_sync | `in_pkt_done_sync` |
| `u_axis_out_gearbox` | `o_axis_tx_*（輸出）` | axis | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `u_axis_reg` | `u_axis_out_gearbox` | axis | `reg_axis_tdata`、`reg_axis_tlast`、`reg_axis_tuser`、`reg_axis_tvalid` |
| `u_axis_reg` | `本層邏輯` | axis | `reg_axis_tkcnt` |
| `本層邏輯` | `u_pkt_cnt_sync` | in_pkt_done | `in_pkt_done` |
| `本層邏輯` | `u_axis_out_gearbox` | axis | `reg_axis_tkeep` |

</details>
