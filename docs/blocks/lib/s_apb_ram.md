# `s_apb_ram`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv)（185 行）。上層：[`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)（`u_config_ram`）、[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_config_ram`）、[`roce_ack`](../rx_parser/roce_ack.md)（`u_host_qp_ram`）。

```mermaid
flowchart LR
  in0(["其他"])
  lg_logic{{"本層邏輯"}}
  n0["u_wr_en_sync<br/>data_sync"]
  n1["u_rd_en_sync<br/>data_sync"]
  n2["u_rdy_sync<br/>data_sync"]
  out5(["其他"])
  in0 -.->|"4 條訊號"| lg_logic
  lg_logic -.->|"reg_wren"| n0
  lg_logic -.->|"reg_rden"| n1
  lg_logic -.->|"reg_rdy_prev"| n2
  lg_logic -.->|"o_rd_data"| out5
  n0 -.->|"o_rd_data_valid"| out5
  n1 -.->|"o_rd_data_valid"| out5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_wr_en_sync` | `data_sync` |  | [L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L108-L112) |  |
| `u_rd_en_sync` | `data_sync` |  | [L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L119-L123) |  |
| `u_rdy_sync` | `data_sync` |  | [L141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L141-L145) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | 4 條訊號 | `i_addr`、`i_rd_en`、`i_wr_data`、`i_wr_en` |
| `u_rd_en_sync` | `其他（輸出）` | o_rd_data_valid | `o_rd_data_valid` |
| `u_wr_en_sync` | `其他（輸出）` | o_rd_data_valid | `o_rd_data_valid` |
| `本層邏輯` | `其他（輸出）` | o_rd_data | `o_rd_data` |
| `本層邏輯` | `u_rd_en_sync` | reg_rden | `reg_rden` |
| `本層邏輯` | `u_rdy_sync` | reg_rdy_prev | `reg_rdy_prev` |
| `本層邏輯` | `u_wr_en_sync` | reg_wren | `reg_wren` |

</details>
