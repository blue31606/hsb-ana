# `spi_ctrl_fsm`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv)（342 行）。上層：[`HOLOLINK_top`](../README.md)（`spi_ctrl_inst`）。行為說明見 [peripherals](../../modules/peripherals.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["其他"])
  lg_logic{{"本層邏輯"}}
  n0[["u_reg_map<br/>s_apb_reg"]]
  n1["data_buffer<br/>dp_ram"]
  n2["spi<br/>spi"]
  out6(["其他"])
  in0 -->|"APB"| n0
  in1 -.->|"SDIO_in"| n2
  lg_logic -.->|"3 條訊號"| n1
  lg_logic -.->|"5 條訊號"| n2
  lg_logic -.->|"o_busy"| out6
  n0 -.->|"4 條訊號"| n2
  n0 -.->|"o_bus_en"| out6
  n1 -.->|"spi_db_data"| n2
  n2 -.->|"3 條訊號"| lg_logic
  n2 -.->|"stat_reg"| n0
  n2 -.->|"4 條訊號"| out6
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L48](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L48-L53) | [s_apb_reg](../lib/s_apb_reg.md) |
| `data_buffer` | `dp_ram` |  | [L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L185-L190) |  |
| `spi` | `spi` |  | [L222](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L222-L224) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `spi` | `其他（輸出）` | 4 條訊號 | `CS_N`、`SCK`、`SDIO_en`、`SDIO_out` |
| `其他（輸入）` | `spi` | SDIO_in | `SDIO_in` |
| `spi` | `本層邏輯` | 3 條訊號 | `cmd_ack`、`rd_data`、`rd_data_valid` |
| `u_reg_map` | `其他（輸出）` | o_bus_en | `o_bus_en` |
| `u_reg_map` | `spi` | 4 條訊號 | `prescaler`、`spi_mode`、`spi_width`、`turnaround_len` |
| `data_buffer` | `spi` | spi_db_data | `spi_db_data` |
| `APB（輸入）` | `u_reg_map` | APB | `ctrl_apb_m2s` |
| `spi` | `u_reg_map` | stat_reg | `stat_reg` |
| `本層邏輯` | `data_buffer` | 3 條訊號 | `db_addr`、`db_wr_data`、`db_wr_en` |
| `本層邏輯` | `其他（輸出）` | o_busy | `o_busy` |
| `本層邏輯` | `spi` | 5 條訊號 | `read`、`start`、`stop`、`turnaround`、`write` |

</details>
