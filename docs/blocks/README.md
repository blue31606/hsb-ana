# Block view：`HOLOLINK_top`（instance 層級）

這個目錄依 RTL 的 instance 名稱畫出每一層的方塊圖，由 [`tools/gen_blocks.py`](../../tools/gen_blocks.py) 從固定 commit 的原始碼產生，請勿手動修改。本頁是最上層的 top view；`HOLOLINK_top` 底下每個還有子 instance 的模組各有一個目錄，往下每一層的模組各一頁，共用元件放在 [lib](lib/README.md)。

目錄：[reset_gen](reset_gen/README.md)、[rx_parser](rx_parser/README.md)、[rx_ls_parser](rx_ls_parser/README.md)、[sys_init](sys_init/README.md)、[ptp_top](ptp_top/README.md)、[glb_ctrl_top](glb_ctrl_top/README.md)、[eth_pkt](eth_pkt/README.md)、[spi_ctrl_fsm](spi_ctrl_fsm/README.md)、[i2c_ctrl_fsm](i2c_ctrl_fsm/README.md)、[uart_ctrl_fsm](uart_ctrl_fsm/README.md)、[routing_table](routing_table/README.md)、[bridge_pkt_proc](bridge_pkt_proc/README.md)、[data_gen](data_gen/README.md)、[packetizer_top](packetizer_top/README.md)、[dp_pkt_top](dp_pkt_top/README.md)、[sensor_tx_pkt_proc](sensor_tx_pkt_proc/README.md)、[tx_stream_buffer](tx_stream_buffer/README.md)、[pause_gen](pause_gen/README.md)、[lib](lib/README.md)。

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

Bridge 模式（`BRIDGE_IF_INST`）、測試資料產生器（`SIF_RX_DATA_GEN`）等由 `ifdef 選擇的 instance 都畫在圖上，以虛線框表示；實際合成哪些由板級的 `HOLOLINK_def.svh` 決定（見 [boards](../boards.md)）。


原始碼：[`fpga/nv_hsb_ip/top/HOLOLINK_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv)（1934 行）。行為說明見 [overview](../architecture/overview.md)。

```mermaid
flowchart LR
  in0(["i_hif_axis_*"])
  in1(["i_sif_axis_*"])
  in2(["其他"])
  lg_logic{{"頂層 glue<br/>init_done 閘控・MAC 位址・pause 合併"}}
  n0[["u_rst_gen<br/>reset_gen"]]
  n2[["u_rx_ls_parser<br/>rx_ls_parser"]]
  n4["u_init_done_sync<br/>data_sync"]
  n5[["u_apb_intc<br/>apb_intc_top"]]
  n7[["u_glb_ctrl<br/>glb_ctrl_top"]]
  n9["u_eeprom_ip_addr_vld_sync<br/>data_sync"]
  n11[["u_ptp_hif_cdc<br/>streaming_cdc"]]
  n12[["u_ptp_apb_cdc<br/>streaming_cdc"]]
  subgraph sg0["gen_rx_parser × HOST_IF_INST"]
    n1[["rx_parser<br/>rx_parser"]]
  end
  subgraph sg1["ifdef N_INIT_REG"]
    n3[["u_sys_init<br/>sys_init"]]
  end
  subgraph sg2["ifndef EXT_PTP"]
    n6[["u_ptp_top<br/>ptp_top"]]
  end
  subgraph sg3["ifdef ENUM_EEPROM"]
    n8["u_eeprom_info<br/>eeprom_info"]
  end
  subgraph sg4["gen_eth_pkt × HOST_IF_INST"]
    n10[["u_eth_pkt<br/>eth_pkt"]]
  end
  subgraph sg5["ifdef SPI_INST"]
    n13[["spi_ctrl_inst<br/>spi_ctrl_fsm"]]
  end
  subgraph sg6["ifdef I2C_INST"]
    n14[["i2c_ctrl_inst<br/>i2c_ctrl_fsm"]]
  end
  subgraph sg7["ifdef UART_INST"]
    n15[["uart_ctrl_inst<br/>uart_ctrl_fsm"]]
  end
  subgraph sg8["ifdef BRIDGE_IF_INST"]
    n17[["u_routing_table<br/>routing_table"]]
    n18[["u_bridge_pkt_proc<br/>bridge_pkt_proc"]]
    subgraph sg9["gen_sif_buffer × BRIDGE_IF_INST"]
      n16[["u_axis_sif_rx_buffer<br/>axis_buffer"]]
    end
  end
  subgraph sg10["ifndef BRIDGE_IF_INST"]
    subgraph sg11["ifdef SENSOR_RX_IF_INST"]
      n21[["u_dp_pkt_top<br/>dp_pkt_top"]]
      subgraph sg12["ifdef SIF_RX_DATA_GEN"]
        subgraph sg13["gen_data_gen_inst × SENSOR_RX_IF_INST"]
          n19[["u_sen_rx_data_gen<br/>data_gen"]]
        end
      end
      subgraph sg14["gen_pack_inst × SENSOR_RX_IF_INST"]
        n20[["packetizer_top_inst<br/>packetizer_top"]]
      end
    end
    subgraph sg15["ifdef SENSOR_TX_IF_INST"]
      n22[["u_sensor_tx_pkt_proc<br/>sensor_tx_pkt_proc"]]
      subgraph sg16["gen_stx_buf × SENSOR_TX_IF_INST"]
        n23[["u_tx_stream_buffer<br/>tx_stream_buffer"]]
      end
      subgraph sg17["gen_pause × HOST_IF_INST"]
        n24[["u_pause_gen<br/>pause_gen"]]
      end
    end
  end
  out29(["o_hif_axis_*"])
  out30(["o_sif_axis_*"])
  out31(["其他"])
  in0 -->|"axis"| n1
  in1 -->|"axis"| n16
  in1 -->|"axis"| n20
  in2 -.->|"3 條訊號"| lg_logic
  in2 -.->|"spi_sdio_i"| n13
  in2 -.->|"i2c_scl_i, i2c_sda_i"| n14
  in2 -.->|"i_uart_cts, i_uart_rx"| n15
  in2 -.->|"enum_data, event_vec"| n2
  in2 -.->|"3 條訊號"| n5
  in2 -.->|"i_gpio"| n7
  lg_logic -.->|"dev_mac_addr"| n1
  lg_logic -.->|"dev_mac_addr"| n2
  lg_logic -.->|"dev_mac_addr"| n21
  lg_logic -.->|"dev_mac_addr, host_pause_req"| n24
  lg_logic -.->|"init_done"| n4
  lg_logic -.->|"dev_mac_addr"| n6
  lg_logic -.->|"i_ptp_sec, o_init_done"| out31
  n1 -->|"axis"| n10
  n1 -->|"axis +2"| n18
  n1 -->|"axis"| n2
  n1 -->|"axis +1"| n22
  n1 -->|"axis"| n6
  n10 -.->|"del_req_val"| n18
  n10 -.->|"pkt_inc"| n2
  n10 -.->|"ptp_val"| n6
  n10 -->|"axis"| out29
  n11 -.->|"ptp_sync_hif_valid"| lg_logic
  n11 -.->|"ptp_nano_sec_sync_hif, ptp_sec_sync_hif"| n2
  n11 -.->|"ptp_nano_sec_sync_hif, ptp_sec_sync_hif"| n21
  n12 -.->|"3 條訊號"| lg_logic
  n13 -.->|"event_vec"| n2
  n13 -.->|"4 條訊號"| out31
  n14 -.->|"event_vec"| n2
  n14 -.->|"o_i2c_scl_en, o_i2c_sda_en"| out31
  n15 -.->|"event_vec"| n2
  n15 -.->|"3 條訊號"| out31
  n16 -->|"axis"| n17
  n16 -->|"axis"| n18
  n17 -.->|"4 條訊號"| n18
  n18 -->|"axis"| n10
  n18 -.->|"rt_mac_addr, rt_mac_req"| n17
  n18 -->|"axis"| out30
  n19 -->|"axis"| n20
  n2 -.->|"dev_ip_addr"| n1
  n2 -->|"axis"| n10
  n2 -.->|"dev_ip_addr"| n21
  n2 -->|"APB"| n5
  n20 -->|"axis +1"| n21
  n21 -->|"axis"| n10
  n22 -->|"axis"| n23
  n23 -.->|"tx_pause_req"| lg_logic
  n23 -.->|"stx_is_ready"| n1
  n23 -.->|"tx_pause_quanta"| n24
  n23 -->|"axis"| out30
  n24 -->|"axis"| n10
  n3 -->|"APB"| n5
  n3 -.->|"sys_init_done"| n8
  n5 -.->|"5 條訊號"| out31
  n6 -->|"axis +1"| lg_logic
  n6 -->|"axis"| n10
  n6 -.->|"ptp_nano_sec, ptp_sec"| n11
  n6 -.->|"ptp_nano_sec, ptp_sec"| n12
  n6 -.->|"4 條訊號"| n2
  n6 -.->|"o_ptp_nanosec, o_ptp_sec"| out31
  n7 -.->|"hsb_ctrl"| lg_logic
  n7 -.->|"o_gpio, o_gpio_dir"| out31
  n8 -.->|"3 條訊號"| lg_logic
  n8 -.->|"eeprom_base_ip_addr, enum_data"| n2
  n8 -->|"APB"| n5
  n8 -.->|"eeprom_ip_addr_vld"| n9
```

連到多個 instance、沒有畫出的訊號：`tx_axis_tready`（u_eth_pkt → 6 個）。

APB 由 `u_apb_intc` 接到 13 個 instance（不畫）：`u_rx_ls_parser`、`u_bridge_pkt_proc`、`u_ptp_top`、`u_glb_ctrl`、`u_dp_pkt_top`、`rx_parser`、`u_eth_pkt`、`spi_ctrl_inst`、`i2c_ctrl_inst`、`uart_ctrl_inst`、`u_sen_rx_data_gen`、`packetizer_top_inst`、`u_tx_stream_buffer`。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_rst_gen` | `reset_gen` |  | [L231](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L231-L234) | [reset_gen](reset_gen/README.md) |
| `rx_parser` | `rx_parser` | for `gen_rx_parser`（i<HOST_IF_INST） | [L383](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L383-L397) | [rx_parser](rx_parser/README.md) |
| `u_rx_ls_parser` | `rx_ls_parser` |  | [L466](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L466-L477) | [rx_ls_parser](rx_ls_parser/README.md) |
| `u_sys_init` | `sys_init` | `ifdef N_INIT_REG` | [L539](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L539-L541) | [sys_init](sys_init/README.md) |
| `u_init_done_sync` | `data_sync` |  | [L583](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L583) |  |
| `u_apb_intc` | `apb_intc_top` |  | [L619](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L619-L629) |  |
| `u_ptp_top` | `ptp_top` | `ifndef EXT_PTP` | [L690](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L690-L697) | [ptp_top](ptp_top/README.md) |
| `u_glb_ctrl` | `glb_ctrl_top` |  | [L776](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L776-L780) | [glb_ctrl_top](glb_ctrl_top/README.md) |
| `u_eeprom_info` | `eeprom_info` | `ifdef ENUM_EEPROM` | [L822](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L822-L825) |  |
| `u_eeprom_ip_addr_vld_sync` | `data_sync` |  | [L886](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L886) |  |
| `u_eth_pkt` | `eth_pkt` | for `gen_eth_pkt`（i<HOST_IF_INST） | [L966](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L966-L972) | [eth_pkt](eth_pkt/README.md) |
| `u_ptp_hif_cdc` | `streaming_cdc` |  | [L1008](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1008-L1012) |  |
| `u_ptp_apb_cdc` | `streaming_cdc` |  | [L1022](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1022-L1026) |  |
| `spi_ctrl_inst` | `spi_ctrl_fsm` | `ifdef SPI_INST` | [L1055](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1055-L1060) | [spi_ctrl_fsm](spi_ctrl_fsm/README.md) |
| `i2c_ctrl_inst` | `i2c_ctrl_fsm` | `ifdef I2C_INST` | [L1105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1105-L1110) | [i2c_ctrl_fsm](i2c_ctrl_fsm/README.md) |
| `uart_ctrl_inst` | `uart_ctrl_fsm` | `ifdef UART_INST` | [L1137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1137-L1145) | [uart_ctrl_fsm](uart_ctrl_fsm/README.md) |
| `u_axis_sif_rx_buffer` | `axis_buffer` | `ifdef BRIDGE_IF_INST`；for `gen_sif_buffer`（m2<BRIDGE_IF_INST） | [L1184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1184-L1191) | [axis_buffer](lib/axis_buffer.md) |
| `u_routing_table` | `routing_table` | `ifdef BRIDGE_IF_INST` | [L1227](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1227-L1232) | [routing_table](routing_table/README.md) |
| `u_bridge_pkt_proc` | `bridge_pkt_proc` | `ifdef BRIDGE_IF_INST` | [L1261](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1261-L1270) | [bridge_pkt_proc](bridge_pkt_proc/README.md) |
| `u_sen_rx_data_gen` | `data_gen` | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST`；`ifdef SIF_RX_DATA_GEN`；for `gen_data_gen_inst`（i<SENSOR_RX_IF_INST） | [L1380](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1380-L1382) | [data_gen](data_gen/README.md) |
| `packetizer_top_inst` | `packetizer_top` | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST`；for `gen_pack_inst`（i<SENSOR_RX_IF_INST） | [L1482](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1482-L1495) | [packetizer_top](packetizer_top/README.md) |
| `u_dp_pkt_top` | `dp_pkt_top` | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST` | [L1555](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1555-L1564) | [dp_pkt_top](dp_pkt_top/README.md) |
| `u_sensor_tx_pkt_proc` | `sensor_tx_pkt_proc` | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST` | [L1659](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1659-L1663) | [sensor_tx_pkt_proc](sensor_tx_pkt_proc/README.md) |
| `u_tx_stream_buffer` | `tx_stream_buffer` | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST`；for `gen_stx_buf`（i<SENSOR_TX_IF_INST） | [L1688](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1688-L1695) | [tx_stream_buffer](tx_stream_buffer/README.md) |
| `u_pause_gen` | `pause_gen` | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST`；for `gen_pause`（i<HOST_IF_INST） | [L1740](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1740-L1742) | [pause_gen](pause_gen/README.md) |
| `assert_sif_input_axis` | `axis_checker` | `ifdef ASSERT_ON`；`ifdef SENSOR_RX_IF_INST`；for（n0 < SENSOR_RX_IF_INST）；assertion，不畫 | [L1799](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1799-L1811) |  |
| `assert_sif_output_axis` | `axis_checker` | `ifdef ASSERT_ON`；`ifdef SENSOR_TX_IF_INST`；for（n2 < SENSOR_TX_IF_INST）；assertion，不畫 | [L1837](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1837-L1849) |  |
| `assert_hif_input_axis` | `axis_checker` | `ifdef ASSERT_ON`；for（n1 < HOST_IF_INST）；assertion，不畫 | [L1874](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1874-L1886) |  |
| `assert_hif_output_axis` | `axis_checker` | `ifdef ASSERT_ON`；for（n1 < HOST_IF_INST）；assertion，不畫 | [L1904](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1904-L1916) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `rx_parser` | `u_eth_pkt` | axis | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_apb_intc` | `其他（輸出）` | 5 條訊號 | `o_apb_paddr`、`o_apb_penable`、`o_apb_psel`、`o_apb_pwdata`、`o_apb_pwrite` |
| `rx_parser` | `u_bridge_pkt_proc` | axis +2 | `brx_axis_tdata`、`brx_axis_tkeep`、`brx_axis_tlast`、`brx_axis_tuser`、`brx_axis_tvalid`、`dest_mac_addr`、`is_ptp_sync_msg` |
| `u_bridge_pkt_proc` | `u_eth_pkt` | axis | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_routing_table` | `u_bridge_pkt_proc` | 4 條訊號 | `chk_del_req`、`is_del_req`、`rt_dest_port`、`rt_dest_val` |
| `u_eth_pkt` | `u_bridge_pkt_proc` | del_req_val | `del_req_val` |
| `rx_parser` | `u_sensor_tx_pkt_proc` | axis +1 | `dest_info`、`stx_axis_tdata`、`stx_axis_tkeep`、`stx_axis_tlast`、`stx_axis_tuser`、`stx_axis_tvalid` |
| `u_rx_ls_parser` | `rx_parser` | dev_ip_addr | `dev_ip_addr` |
| `u_rx_ls_parser` | `u_dp_pkt_top` | dev_ip_addr | `dev_ip_addr` |
| `u_dp_pkt_top` | `u_eth_pkt` | axis | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_eeprom_info` | `u_rx_ls_parser` | eeprom_base_ip_addr, enum_data | `eeprom_base_ip_addr`、`enum_data` |
| `u_eeprom_info` | `頂層 glue` | 3 條訊號 | `eeprom_crc_err`、`eeprom_dval`、`eeprom_mac_addr` |
| `u_eeprom_info` | `u_eeprom_ip_addr_vld_sync` | eeprom_ip_addr_vld | `eeprom_ip_addr_vld` |
| `其他（輸入）` | `頂層 glue` | 3 條訊號 | `endif`、`i_enum_vld`、`i_mac_addr` |
| `u_glb_ctrl` | `頂層 glue` | hsb_ctrl | `hsb_ctrl` |
| `i2c_ctrl_inst` | `其他（輸出）` | o_i2c_scl_en, o_i2c_sda_en | `o_i2c_scl_en`、`o_i2c_sda_en` |
| `i2c_ctrl_inst` | `u_rx_ls_parser` | event_vec | `event_vec` |
| `其他（輸入）` | `u_apb_intc` | 3 條訊號 | `apb_prdata`、`apb_pready`、`apb_pserr` |
| `其他（輸入）` | `u_rx_ls_parser` | enum_data, event_vec | `enum_data`、`event_vec` |
| `其他（輸入）` | `u_glb_ctrl` | i_gpio | `i_gpio` |
| `i_hif_axis_*（輸入）` | `rx_parser` | axis | `i_hif_axis_tdata`、`i_hif_axis_tkeep`、`i_hif_axis_tlast`、`i_hif_axis_tuser`、`i_hif_axis_tvalid` |
| `其他（輸入）` | `i2c_ctrl_inst` | i2c_scl_i, i2c_sda_i | `i2c_scl_i`、`i2c_sda_i` |
| `i_sif_axis_*（輸入）` | `u_axis_sif_rx_buffer` | axis | `i_sif_axis_tdata`、`i_sif_axis_tkeep`、`i_sif_axis_tlast`、`i_sif_axis_tvalid` |
| `i_sif_axis_*（輸入）` | `packetizer_top_inst` | axis | `sen_rx_mux_axis_tdata`、`sen_rx_mux_axis_tkeep`、`sen_rx_mux_axis_tlast`、`sen_rx_mux_axis_tuser`、`sen_rx_mux_axis_tvalid` |
| `其他（輸入）` | `spi_ctrl_inst` | spi_sdio_i | `spi_sdio_i` |
| `其他（輸入）` | `uart_ctrl_inst` | i_uart_cts, i_uart_rx | `i_uart_cts`、`i_uart_rx` |
| `rx_parser` | `u_rx_ls_parser` | axis | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid` |
| `u_rx_ls_parser` | `u_eth_pkt` | axis | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_rx_ls_parser` | `u_apb_intc` | APB | `m_apb_m2s` |
| `u_sys_init` | `u_apb_intc` | APB | `m_apb_m2s` |
| `u_eeprom_info` | `u_apb_intc` | APB | `m_apb_m2s` |
| `u_glb_ctrl` | `其他（輸出）` | o_gpio, o_gpio_dir | `o_gpio`、`o_gpio_dir` |
| `u_eth_pkt` | `o_hif_axis_*（輸出）` | axis | `o_hif_axis_tdata`、`o_hif_axis_tkeep`、`o_hif_axis_tlast`、`o_hif_axis_tuser`、`o_hif_axis_tvalid` |
| `u_bridge_pkt_proc` | `o_sif_axis_*（輸出）` | axis | `o_sif_axis_tdata`、`o_sif_axis_tkeep`、`o_sif_axis_tlast`、`o_sif_axis_tvalid` |
| `uart_ctrl_inst` | `其他（輸出）` | 3 條訊號 | `o_uart_busy`、`o_uart_rts`、`o_uart_tx` |
| `u_pause_gen` | `u_eth_pkt` | axis | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_eth_pkt` | `u_rx_ls_parser` | pkt_inc | `pkt_inc` |
| `packetizer_top_inst` | `u_dp_pkt_top` | axis +1 | `pkt_rx_axis_tdata`、`pkt_rx_axis_tkeep`、`pkt_rx_axis_tlast`、`pkt_rx_axis_tuser`、`pkt_rx_axis_tvalid`、`sif_sof` |
| `u_ptp_top` | `u_rx_ls_parser` | 4 條訊號 | `hsb_stat`、`pps`、`ptp_nano_sec`、`ptp_sec` |
| `u_ptp_top` | `頂層 glue` | axis +1 | `ptp_frac_nano_sec`、`ptp_tx_axis_tvalid` |
| `u_ptp_top` | `其他（輸出）` | o_ptp_nanosec, o_ptp_sec | `o_ptp_nanosec`、`o_ptp_sec` |
| `u_ptp_top` | `u_ptp_hif_cdc` | ptp_nano_sec, ptp_sec | `ptp_nano_sec`、`ptp_sec` |
| `u_ptp_top` | `u_ptp_apb_cdc` | ptp_nano_sec, ptp_sec | `ptp_nano_sec`、`ptp_sec` |
| `u_ptp_apb_cdc` | `頂層 glue` | 3 條訊號 | `ptp_nano_sec_sync_apb`、`ptp_sec_sync_apb`、`ptp_sync_apb_valid` |
| `u_ptp_hif_cdc` | `u_rx_ls_parser` | ptp_nano_sec_sync_hif, ptp_sec_sync_hif | `ptp_nano_sec_sync_hif`、`ptp_sec_sync_hif` |
| `u_ptp_hif_cdc` | `u_dp_pkt_top` | ptp_nano_sec_sync_hif, ptp_sec_sync_hif | `ptp_nano_sec_sync_hif`、`ptp_sec_sync_hif` |
| `rx_parser` | `u_ptp_top` | axis | `ptp_rx_axis_tdata`、`ptp_rx_axis_tkeep`、`ptp_rx_axis_tlast`、`ptp_rx_axis_tuser`、`ptp_rx_axis_tvalid` |
| `u_ptp_hif_cdc` | `頂層 glue` | ptp_sync_hif_valid | `ptp_sync_hif_valid` |
| `u_ptp_top` | `u_eth_pkt` | axis | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser` |
| `u_eth_pkt` | `u_ptp_top` | ptp_val | `ptp_val` |
| `u_bridge_pkt_proc` | `u_routing_table` | rt_mac_addr, rt_mac_req | `rt_mac_addr`、`rt_mac_req` |
| `u_sensor_tx_pkt_proc` | `u_tx_stream_buffer` | axis | `sbuf_axis_tdata`、`sbuf_axis_tkeep`、`sbuf_axis_tlast`、`sbuf_axis_tuser`、`sbuf_axis_tvalid` |
| `u_sen_rx_data_gen` | `packetizer_top_inst` | axis | `sen_rx_mux_axis_tdata`、`sen_rx_mux_axis_tkeep`、`sen_rx_mux_axis_tlast`、`sen_rx_mux_axis_tuser`、`sen_rx_mux_axis_tvalid` |
| `u_axis_sif_rx_buffer` | `u_routing_table` | axis | `sif_buf_axis_tdata`、`sif_buf_axis_tkeep`、`sif_buf_axis_tlast`、`sif_buf_axis_tvalid` |
| `u_axis_sif_rx_buffer` | `u_bridge_pkt_proc` | axis | `sif_buf_axis_tdata`、`sif_buf_axis_tkeep`、`sif_buf_axis_tlast`、`sif_buf_axis_tvalid` |
| `spi_ctrl_inst` | `其他（輸出）` | 4 條訊號 | `o_spi_csn`、`o_spi_oen`、`o_spi_sck`、`o_spi_sdio` |
| `spi_ctrl_inst` | `u_rx_ls_parser` | event_vec | `event_vec` |
| `u_tx_stream_buffer` | `rx_parser` | stx_is_ready | `stx_is_ready` |
| `u_sys_init` | `u_eeprom_info` | sys_init_done | `sys_init_done` |
| `u_tx_stream_buffer` | `o_sif_axis_*（輸出）` | axis | `o_sif_axis_tdata`、`o_sif_axis_tkeep`、`o_sif_axis_tlast`、`o_sif_axis_tuser`、`o_sif_axis_tvalid` |
| `u_tx_stream_buffer` | `u_pause_gen` | tx_pause_quanta | `tx_pause_quanta` |
| `u_tx_stream_buffer` | `頂層 glue` | tx_pause_req | `tx_pause_req` |
| `uart_ctrl_inst` | `u_rx_ls_parser` | event_vec | `event_vec` |
| `頂層 glue` | `rx_parser` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_rx_ls_parser` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_ptp_top` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_dp_pkt_top` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_pause_gen` | dev_mac_addr, host_pause_req | `dev_mac_addr`、`host_pause_req` |
| `頂層 glue` | `其他（輸出）` | i_ptp_sec, o_init_done | `i_ptp_sec`、`o_init_done` |
| `頂層 glue` | `u_init_done_sync` | init_done | `init_done` |

</details>
