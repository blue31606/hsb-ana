# `s_apb_reg`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv)（220 行）。上層：[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`u_reg_map`）、[`data_gen`](../data_gen/README.md)（`u_s_data_gen_apb_reg`）、[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_reg_map`）、[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`u_reg_map`）、[`eth_pkt`](../eth_pkt/README.md)（`u_reg_map`）、[`glb_ctrl_top`](../glb_ctrl_top/README.md)（`u_reg_map`）、[`i2c_ctrl_fsm`](../i2c_ctrl_fsm/README.md)（`u_reg_map`）、[`packetizer_top`](../packetizer_top/README.md)（`u_reg_map`）、[`ptp_top`](../ptp_top/README.md)（`u_reg_map`）、[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_reg_map`）、[`rx_parser`](../rx_parser/README.md)（`u_reg_map`）、[`tx_stream_buffer`](../tx_stream_buffer/README.md)（`u_sensor_tx_data_regs`）、[`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md)（`u_reg_map`）、[`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)（`u_reg_map`）。行為說明見 [lib](../../modules/lib.md)。

```mermaid
flowchart LR
  in0(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0["u_ctrl_cdc<br/>reg_cdc ×N"]
  class n0 cond
  n1["u_ctrl_cdc<br/>reg_cdc ×N"]
  class n1 cond
  out4(["其他"])
  in0 -.->|"i_stat"| n1
  logic -.->|"reg_ctrl, reg_wdval"| n0
  n0 -.->|"o_ctrl"| out4
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_ctrl_cdc` | `reg_cdc` | for（i<N_CTRL）；else | [L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L173-L175) |  |
| `u_ctrl_cdc` | `reg_cdc` | for（i<N_STAT）；else | [L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L203) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `u_ctrl_cdc` | i_stat | `i_stat` |
| `u_ctrl_cdc` | `其他（輸出）` | o_ctrl | `o_ctrl` |
| `本層邏輯` | `u_ctrl_cdc` | reg_ctrl, reg_wdval | `reg_ctrl`、`reg_wdval` |

</details>
