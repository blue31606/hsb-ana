# `ctrl_bus_evt_fsm`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv)（392 行）。上層：[`ctrl_bus_evt_int`](ctrl_bus_evt_int.md)（`u_ctrl_bus_evt_fsm`）。行為說明見 [event](../../modules/event.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0[["u_config_ram<br/>s_apb_ram"]]
  n1["u_reg_fifo<br/>reg_fifo"]
  n2["u_priority_arb<br/>priority_arb"]
  out6(["APB"])
  out7(["其他"])
  in0 -->|"APB"| n0
  in1 -.->|"i_timeout"| logic
  in1 -.->|"i_evt_vec"| n1
  logic -.->|"4 條訊號"| n0
  logic -.->|"fifo_rd"| n1
  logic -.->|"4 條訊號"| n2
  logic -->|"APB"| out6
  logic -.->|"3 條訊號"| out7
  n0 -.->|"ram_data, ram_data_valid"| logic
  n1 -.->|"fifo_dval, fifo_empty"| logic
  n1 -.->|"req"| n2
  n2 -.->|"evt_arb_gnt"| logic
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_config_ram` | `s_apb_ram` |  | [L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L75-L79) | [s_apb_ram](../lib/s_apb_ram.md) |
| `u_reg_fifo` | `reg_fifo` |  | [L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L106-L109) |  |
| `u_priority_arb` | `priority_arb` |  | [L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L165-L167) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_priority_arb` | `本層邏輯` | evt_arb_gnt | `evt_arb_gnt` |
| `u_reg_fifo` | `u_priority_arb` | req | `req` |
| `u_reg_fifo` | `本層邏輯` | fifo_dval, fifo_empty | `fifo_dval`、`fifo_empty` |
| `APB（輸入）` | `u_config_ram` | APB | `i_apb_m2s` |
| `其他（輸入）` | `u_reg_fifo` | i_evt_vec | `i_evt_vec` |
| `其他（輸入）` | `本層邏輯` | i_timeout | `i_timeout` |
| `u_config_ram` | `本層邏輯` | ram_data, ram_data_valid | `ram_data`、`ram_data_valid` |
| `本層邏輯` | `u_priority_arb` | 4 條訊號 | `IDLE`、`evt_state`、`fifo_active`、`mask` |
| `本層邏輯` | `u_reg_fifo` | fifo_rd | `fifo_rd` |
| `本層邏輯` | `APB（輸出）` | APB | `o_apb_m2s` |
| `本層邏輯` | `其他（輸出）` | 3 條訊號 | `o_error`、`o_evt_vec`、`o_timeout` |
| `本層邏輯` | `u_config_ram` | 4 條訊號 | `ram_addr`、`ram_rd_en`、`ram_wr_data`、`ram_wr_en` |

</details>
