# `uart_ctrl_fsm`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv)（629 行）。上層：[`HOLOLINK_top`](../README.md)（`uart_ctrl_inst`）。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["其他"])
  lg_logic{{"本層邏輯"}}
  n0[["u_reg_map<br/>s_apb_reg"]]
  n1["tx_fifo<br/>sc_fifo"]
  n2["rx_fifo<br/>sc_fifo"]
  n3["uart_core<br/>uart"]
  n4["uart_int_pulse_gen<br/>edge_to_pulse"]
  out8(["其他"])
  in0 -->|"APB"| n0
  in0 -->|"APB"| n1
  in1 -.->|"stat_reg"| n0
  in1 -.->|"tx_fifo_rd"| n1
  in1 -.->|"6 條訊號"| n3
  in1 -.->|"uart_rts"| out8
  lg_logic -.->|"rx_fifo_rd"| n2
  lg_logic -.->|"data_width_actual"| n3
  n0 -.->|"tx_fifo_rd"| n1
  n0 -.->|"13 條訊號"| n3
  n0 -.->|"5 條訊號"| n4
  n0 -.->|"uart_rts"| out8
  n1 -.->|"tx_fifo_aempty_hw, tx_fifo_afull_hw"| lg_logic
  n1 -.->|"stat_reg"| n0
  n1 -.->|"uart_tx_data, uart_tx_valid"| n3
  n1 -.->|"uart_busy"| out8
  n2 -.->|"4 條訊號"| lg_logic
  n2 -.->|"stat_reg"| n0
  n2 -.->|"uart_rx_ready"| n3
  n2 -.->|"rx_not_empty_int_status"| n4
  n2 -.->|"uart_busy"| out8
  n3 -.->|"3 條訊號"| lg_logic
  n3 -.->|"stat_reg"| n0
  n3 -.->|"tx_fifo_rd"| n1
  n3 -.->|"rx_fifo_din, rx_fifo_wr_safe"| n2
  n3 -.->|"uart_busy, uart_tx"| out8
  n4 -.->|"uart_interrupt"| out8
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L65](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L65-L70) | [s_apb_reg](../lib/s_apb_reg.md) |
| `tx_fifo` | `sc_fifo` |  | [L257](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L257-L263) |  |
| `rx_fifo` | `sc_fifo` |  | [L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L312-L318) |  |
| `uart_core` | `uart` |  | [L364](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L364-L367) |  |
| `uart_int_pulse_gen` | `edge_to_pulse` |  | [L496](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L496-L500) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_map` | `uart_core` | 13 條訊號 | `baud_div`、`glitch_data_bit_majority`、`glitch_filter_en`、`glitch_start_bit_majority`、`glitch_window_width`、`loopback_en`、`parity_mode`、`rx_enable` …（共 13） |
| `u_reg_map` | `uart_int_pulse_gen` | 5 條訊號 | `rx_glitch_error_int_status`、`rx_not_empty_int_status`、`tx_aempty_int_status`、`tx_afull_int_status`、`tx_empty_int_status` |
| `u_reg_map` | `tx_fifo` | tx_fifo_rd | `tx_fifo_rd` |
| `u_reg_map` | `其他（輸出）` | uart_rts | `uart_rts` |
| `APB（輸入）` | `u_reg_map` | APB | `ctrl_apb_m2s` |
| `APB（輸入）` | `tx_fifo` | APB | `tx_fifo_din` |
| `rx_fifo` | `本層邏輯` | 4 條訊號 | `rx_fifo_aempty_hw`、`rx_fifo_afull_hw`、`rx_fifo_dout`、`rx_fifo_dval` |
| `rx_fifo` | `uart_int_pulse_gen` | rx_not_empty_int_status | `rx_not_empty_int_status` |
| `rx_fifo` | `u_reg_map` | stat_reg | `stat_reg` |
| `rx_fifo` | `其他（輸出）` | uart_busy | `uart_busy` |
| `rx_fifo` | `uart_core` | uart_rx_ready | `uart_rx_ready` |
| `uart_core` | `本層邏輯` | 3 條訊號 | `rx_frame_error`、`rx_glitch_error`、`rx_parity_error` |
| `tx_fifo` | `本層邏輯` | tx_fifo_aempty_hw, tx_fifo_afull_hw | `tx_fifo_aempty_hw`、`tx_fifo_afull_hw` |
| `tx_fifo` | `uart_core` | uart_tx_data, uart_tx_valid | `uart_tx_data`、`uart_tx_valid` |
| `tx_fifo` | `u_reg_map` | stat_reg | `stat_reg` |
| `tx_fifo` | `其他（輸出）` | uart_busy | `uart_busy` |
| `其他（輸入）` | `u_reg_map` | stat_reg | `stat_reg` |
| `其他（輸入）` | `tx_fifo` | tx_fifo_rd | `tx_fifo_rd` |
| `其他（輸入）` | `uart_core` | 6 條訊號 | `rx_enable`、`tx_enable`、`uart_enable`、`uart_rts`、`uart_rx`、`uart_tx_valid` |
| `其他（輸入）` | `其他（輸出）` | uart_rts | `uart_rts` |
| `uart_int_pulse_gen` | `其他（輸出）` | uart_interrupt | `uart_interrupt` |
| `uart_core` | `rx_fifo` | rx_fifo_din, rx_fifo_wr_safe | `rx_fifo_din`、`rx_fifo_wr_safe` |
| `uart_core` | `u_reg_map` | stat_reg | `stat_reg` |
| `uart_core` | `其他（輸出）` | uart_busy, uart_tx | `uart_busy`、`uart_tx` |
| `uart_core` | `tx_fifo` | tx_fifo_rd | `tx_fifo_rd` |
| `本層邏輯` | `uart_core` | data_width_actual | `data_width_actual` |
| `本層邏輯` | `rx_fifo` | rx_fifo_rd | `rx_fifo_rd` |

</details>
