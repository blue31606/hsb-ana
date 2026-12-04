# `i2c_ctrl_fsm`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv)（379 行）。上層：[`HOLOLINK_top`](../README.md)（`i2c_ctrl_inst`）。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["其他"])
  lg_logic{{"本層邏輯"}}
  n0[["u_reg_map<br/>s_apb_reg"]]
  n1["data_buffer<br/>dp_ram"]
  n2["i2c_ctrl_byte_inst<br/>i2c"]
  out6(["其他"])
  in0 -->|"APB"| n0
  in1 -.->|"i_start"| lg_logic
  in1 -.->|"scl_i, sda_i"| n2
  lg_logic -.->|"3 條訊號"| n1
  lg_logic -.->|"4 條訊號"| n2
  lg_logic -.->|"o_busy"| out6
  n0 -.->|"3 條訊號"| n2
  n0 -.->|"o_bus_en"| out6
  n1 -.->|"din"| n2
  n2 -.->|"3 條訊號"| lg_logic
  n2 -.->|"stat_reg"| n0
  n2 -.->|"4 條訊號"| out6
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L59-L65) | [s_apb_reg](../lib/s_apb_reg.md) |
| `data_buffer` | `dp_ram` |  | [L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L192-L197) |  |
| `i2c_ctrl_byte_inst` | `i2c` |  | [L241](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L241) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i2c_ctrl_byte_inst` | `本層邏輯` | 3 條訊號 | `ack_out`、`i2c_al`、`i2c_busy` |
| `i2c_ctrl_byte_inst` | `其他（輸出）` | 4 條訊號 | `o_data`、`o_data_valid`、`scl_o`、`sda_o` |
| `u_reg_map` | `i2c_ctrl_byte_inst` | 3 條訊號 | `din`、`i2c_scl_timeout`、`start` |
| `u_reg_map` | `其他（輸出）` | o_bus_en | `o_bus_en` |
| `data_buffer` | `i2c_ctrl_byte_inst` | din | `din` |
| `APB（輸入）` | `u_reg_map` | APB | `ctrl_apb_m2s` |
| `其他（輸入）` | `本層邏輯` | i_start | `i_start` |
| `i2c_ctrl_byte_inst` | `u_reg_map` | stat_reg | `stat_reg` |
| `其他（輸入）` | `i2c_ctrl_byte_inst` | scl_i, sda_i | `scl_i`、`sda_i` |
| `本層邏輯` | `i2c_ctrl_byte_inst` | 4 條訊號 | `ack_in`、`read`、`stop`、`write` |
| `本層邏輯` | `data_buffer` | 3 條訊號 | `db_addr`、`db_wr_data`、`db_wr_en` |
| `本層邏輯` | `其他（輸出）` | o_busy | `o_busy` |

</details>
