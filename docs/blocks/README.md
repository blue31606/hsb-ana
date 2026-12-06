# `HOLOLINK_top`

原始碼：[`fpga/nv_hsb_ip/top/HOLOLINK_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv)（1934 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](viewer.html) 用瀏覽器開啟。

## 方塊圖

[![HOLOLINK_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [頂層 glue](HOLOLINK_top-logic.md) | 頂層自己的 always / assign… |

## 說明

HSB IP 的頂層。左邊是 host 埠（HIF）與感測器埠（SIF）的輸入，右邊是送往 MAC 的輸出；中間依功能分成 Data Plane（`packetizer_top` → `dp_pkt_top` → `eth_pkt`）、控制平面（`rx_parser` → `rx_ls_parser`、APB 暫存器）、PTP、感測器 TX、周邊控制器。每個方塊都可以點進去，一路往下到沒有子 instance 的模組。

Bridge 模式（`BRIDGE_IF_INST`）、測試資料產生器（`SIF_RX_DATA_GEN`）等由 `ifdef 選擇的 instance 都畫在圖上，以虛線框表示；實際合成哪些由板級的 `HOLOLINK_def.svh` 決定（見[板級整合](system/boards.md)）。

### 系統層級

| 頁面 | 內容 |
|---|---|
| [架構總覽](system/overview.md) | HSB 在 FPGA 裡的位置、時脈域與跨時脈地圖、編譯參數、資料路徑全貌、`eth_pkt` 輸入埠分配 |
| [端到端流程](system/flow.md) | 上電、enumeration、控制平面、時間同步、設定 Data Plane、一個 frame 的傳送 |
| [效能分析](system/performance.md) | 介面頻寬、封包效率、封包間隔逐拍模型、延遲、反壓鏈 |
| [板級整合](system/boards.md) | 各板級的設定比較、周邊與感測器接收路徑 |
| [位址空間與 RAM](system/memory-map.md) | 解碼層級與位址表 |
| [暫存器總表](system/registers.md) | 全部 APB 暫存器 |
| [暫存器與 RAM 對照總表](system/regmap.md) | 每個暫存器的位元欄位與 RTL 接線、APB RAM 的配置（含 4K / 非 4K） |
| [周邊控制器總覽](system/peripherals.md) | I2C / SPI / UART / GPIO 的共通部分 |
| [跨時脈元件與使用檢查](system/cdc.md) | CDC 元件與 HSB 中的使用檢查 |
| [模擬環境](system/testbench.md) | 上游的 `nv_hsb_ip_simple_tb` |
| [問題清單](system/issues.md) | 全部問題的索引（每項的內容在所屬模組頁） |
| [共用元件](lib/README.md) | `lib_axis/`、`lib_apb/`、`misc/` 的元件一覽 |
| [圖的讀法](system/reading.md) | 顏色、擺放、連線與頁面順序的規則 |

### 匯流排多工（`HOLOLINK_top`）

[L1036–L1131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1036-L1131)：

| | 選中的匯流排 | 未選中的匯流排 |
|---|---|---|
| SPI | 驅動 CS、SCK、SDIO | CS = 1、SCK = 0、SDIO 不驅動 |
| I2C | SCL / SDA 由控制器驅動 | `*_en = 1`（釋放，open-drain 拉高） |

一次只能使用一組匯流排。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `BUILD_REV` | `48'h0` |  |

## 注意事項

### TX-8

**中**｜每個 `pause_gen` 都接 `tx_pause_quanta[0]`，其他 SIF TX 的 quanta 無效

- 觸發條件：多個 SIF TX 設定不同的 quanta
- 確認方法：R
- 建議修正：見 F-6（見下方）
- 定向測試 S10 `dt_pause_quanta`（系統（`SENSOR_TX_IF_INST ≥ 2`））：激勵：sensor 0 quanta `0x1111`、不啟用 PAUSE；sensor 1 quanta `0x2222`、AFULL = 1、輸出停住，送一包給 sensor 1；判斷：PAUSE 請求上升時 `pause_gen.i_pause_time = 0x2222`；在 `41cecaa` 上預期：`0x1111`，失敗

#### 修正草稿 F-6：pause quanta 索引

[HOLOLINK_top.sv#L1747](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1747)：`pause_gen` 是每個 host 埠一份，而 quanta 是每個 SIF TX 一份。正確的接法取決於 pause 要求來自哪個 SIF TX：

```diff
-          .i_pause_time           ( tx_pause_quanta[0]                    ),
+          .i_pause_time           ( tx_pause_quanta[pause_src_idx[i]]     ),  // SIF TX that raised host_pause_req[i]
```

`pause_src_idx` 需要在產生 `host_pause_req` 的地方一併記錄。如果一個 host 埠只對應一個 SIF TX，可以直接用固定的對應表。

### NT-1

**註**｜`eth_pkt` 輸入埠的註解順序與實際不符（[overview §6](system/overview.md#6-eth_pkt-輸入埠分配)）

## Instance

APB 由 `u_apb_intc` 接到 13 個 instance（不畫）：`u_rx_ls_parser`、`u_bridge_pkt_proc`、`u_ptp_top`、`u_glb_ctrl`、`u_dp_pkt_top`、`rx_parser`、`u_eth_pkt`、`spi_ctrl_inst`、`i2c_ctrl_inst`、`uart_ctrl_inst`、`u_sen_rx_data_gen`、`packetizer_top_inst`、`u_tx_stream_buffer`。

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_rst_gen` | [`reset_gen`](reset_gen/README.md) |  | [L231](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L231-L234) |
| `rx_parser` | [`rx_parser`](rx_parser/README.md) | for `gen_rx_parser`（i<HOST_IF_INST） | [L383](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L383-L397) |
| `u_rx_ls_parser` | [`rx_ls_parser`](rx_ls_parser/README.md) |  | [L466](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L466-L477) |
| `u_sys_init` | [`sys_init`](sys_init/README.md) | `ifdef N_INIT_REG` | [L539](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L539-L541) |
| `u_init_done_sync` | [`data_sync`](lib/data_sync.md) |  | [L583](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L583) |
| `u_apb_intc` | [`apb_intc_top`](lib/apb_intc_top.md) |  | [L619](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L619-L629) |
| `u_ptp_top` | [`ptp_top`](ptp_top/README.md) | `ifndef EXT_PTP` | [L690](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L690-L697) |
| `u_glb_ctrl` | [`glb_ctrl_top`](glb_ctrl_top/README.md) |  | [L776](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L776-L780) |
| `u_eeprom_info` | [`eeprom_info`](eeprom_info/README.md) | `ifdef ENUM_EEPROM` | [L822](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L822-L825) |
| `u_eeprom_ip_addr_vld_sync` | [`data_sync`](lib/data_sync.md) |  | [L886](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L886) |
| `u_eth_pkt` | [`eth_pkt`](eth_pkt/README.md) | for `gen_eth_pkt`（i<HOST_IF_INST） | [L966](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L966-L972) |
| `u_ptp_hif_cdc` | [`streaming_cdc`](lib/streaming_cdc.md) |  | [L1008](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1008-L1012) |
| `u_ptp_apb_cdc` | [`streaming_cdc`](lib/streaming_cdc.md) |  | [L1022](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1022-L1026) |
| `spi_ctrl_inst` | [`spi_ctrl_fsm`](spi_ctrl_fsm/README.md) | `ifdef SPI_INST` | [L1055](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1055-L1060) |
| `i2c_ctrl_inst` | [`i2c_ctrl_fsm`](i2c_ctrl_fsm/README.md) | `ifdef I2C_INST` | [L1105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1105-L1110) |
| `uart_ctrl_inst` | [`uart_ctrl_fsm`](uart_ctrl_fsm/README.md) | `ifdef UART_INST` | [L1137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1137-L1145) |
| `u_axis_sif_rx_buffer` | [`axis_buffer`](lib/axis_buffer.md) | `ifdef BRIDGE_IF_INST`；for `gen_sif_buffer`（m2<BRIDGE_IF_INST） | [L1184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1184-L1191) |
| `u_routing_table` | [`routing_table`](routing_table/README.md) | `ifdef BRIDGE_IF_INST` | [L1227](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1227-L1232) |
| `u_bridge_pkt_proc` | [`bridge_pkt_proc`](bridge_pkt_proc/README.md) | `ifdef BRIDGE_IF_INST` | [L1261](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1261-L1270) |
| `u_sen_rx_data_gen` | [`data_gen`](data_gen/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST`；`ifdef SIF_RX_DATA_GEN`；for `gen_data_gen_inst`（i<SENSOR_RX_IF_INST） | [L1380](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1380-L1382) |
| `packetizer_top_inst` | [`packetizer_top`](packetizer_top/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST`；for `gen_pack_inst`（i<SENSOR_RX_IF_INST） | [L1482](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1482-L1495) |
| `u_dp_pkt_top` | [`dp_pkt_top`](dp_pkt_top/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST` | [L1555](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1555-L1564) |
| `u_sensor_tx_pkt_proc` | [`sensor_tx_pkt_proc`](sensor_tx_pkt_proc/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST` | [L1659](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1659-L1663) |
| `u_tx_stream_buffer` | [`tx_stream_buffer`](tx_stream_buffer/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST`；for `gen_stx_buf`（i<SENSOR_TX_IF_INST） | [L1688](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1688-L1695) |
| `u_pause_gen` | [`pause_gen`](pause_gen/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST`；for `gen_pause`（i<HOST_IF_INST） | [L1740](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1740-L1742) |
| `assert_sif_input_axis` | [`axis_checker`](lib/axis_checker.md) | `ifdef ASSERT_ON`；`ifdef SENSOR_RX_IF_INST`；for（n0 < SENSOR_RX_IF_INST）；assertion，不畫 | [L1799](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1799-L1811) |
| `assert_sif_output_axis` | [`axis_checker`](lib/axis_checker.md) | `ifdef ASSERT_ON`；`ifdef SENSOR_TX_IF_INST`；for（n2 < SENSOR_TX_IF_INST）；assertion，不畫 | [L1837](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1837-L1849) |
| `assert_hif_input_axis` | [`axis_checker`](lib/axis_checker.md) | `ifdef ASSERT_ON`；for（n1 < HOST_IF_INST）；assertion，不畫 | [L1874](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1874-L1886) |
| `assert_hif_output_axis` | [`axis_checker`](lib/axis_checker.md) | `ifdef ASSERT_ON`；for（n1 < HOST_IF_INST）；assertion，不畫 | [L1904](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1904-L1916) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `rx_parser` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_apb_intc` | `其他（輸出）` | o_apb_paddr 等 5 條 | `o_apb_paddr`、`o_apb_penable`、`o_apb_psel`、`o_apb_pwdata`、`o_apb_pwrite` |
| `rx_parser` | `u_bridge_pkt_proc` | brx_axis_*<br/>＋dest_mac_addr、is_ptp_sync_msg | `brx_axis_tdata`、`brx_axis_tkeep`、`brx_axis_tlast`、`brx_axis_tuser`、`brx_axis_tvalid`、`dest_mac_addr`、`is_ptp_sync_msg` |
| `u_bridge_pkt_proc` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_routing_table` | `u_bridge_pkt_proc` | chk_del_req 等 4 條 | `chk_del_req`、`is_del_req`、`rt_dest_port`、`rt_dest_val` |
| `u_eth_pkt` | `u_bridge_pkt_proc` | del_req_val | `del_req_val` |
| `rx_parser` | `u_sensor_tx_pkt_proc` | stx_axis_*<br/>＋dest_info | `dest_info`、`stx_axis_tdata`、`stx_axis_tkeep`、`stx_axis_tlast`、`stx_axis_tuser`、`stx_axis_tvalid` |
| `u_rx_ls_parser` | `rx_parser` | dev_ip_addr | `dev_ip_addr` |
| `u_rx_ls_parser` | `u_dp_pkt_top` | dev_ip_addr | `dev_ip_addr` |
| `u_dp_pkt_top` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_eeprom_info` | `u_rx_ls_parser` | eeprom_base_ip_addr、enum_data | `eeprom_base_ip_addr`、`enum_data` |
| `u_eeprom_info` | `頂層 glue` | eeprom_crc_err 等 3 條 | `eeprom_crc_err`、`eeprom_dval`、`eeprom_mac_addr` |
| `u_eeprom_info` | `u_eeprom_ip_addr_vld_sync` | eeprom_ip_addr_vld | `eeprom_ip_addr_vld` |
| `u_glb_ctrl` | `頂層 glue` | hsb_ctrl | `hsb_ctrl` |
| `i2c_ctrl_inst` | `其他（輸出）` | o_i2c_scl_en、o_i2c_sda_en | `o_i2c_scl_en`、`o_i2c_sda_en` |
| `i2c_ctrl_inst` | `u_rx_ls_parser` | event_vec | `event_vec` |
| `其他（輸入）` | `u_apb_intc` | apb_prdata 等 3 條 | `apb_prdata`、`apb_pready`、`apb_pserr` |
| `其他（輸入）` | `u_rx_ls_parser` | enum_data 等 3 條 | `enum_data`、`event_vec`、`ptp_nano_sec` |
| `其他（輸入）` | `頂層 glue` | i_enum_vld、i_mac_addr | `i_enum_vld`、`i_mac_addr` |
| `其他（輸入）` | `u_glb_ctrl` | i_gpio | `i_gpio` |
| `i_hif_axis_*（輸入）` | `rx_parser` | i_hif_axis_* | `i_hif_axis_tdata`、`i_hif_axis_tkeep`、`i_hif_axis_tlast`、`i_hif_axis_tuser`、`i_hif_axis_tvalid` |
| `其他（輸入）` | `i2c_ctrl_inst` | i2c_scl_i、i2c_sda_i | `i2c_scl_i`、`i2c_sda_i` |
| `其他（輸入）` | `其他（輸出）` | o_ptp_nanosec | `o_ptp_nanosec` |
| `其他（輸入）` | `u_ptp_hif_cdc` | ptp_nano_sec | `ptp_nano_sec` |
| `其他（輸入）` | `u_ptp_apb_cdc` | ptp_nano_sec | `ptp_nano_sec` |
| `i_sif_axis_*（輸入）` | `u_axis_sif_rx_buffer` | i_sif_axis_* | `i_sif_axis_tdata`、`i_sif_axis_tkeep`、`i_sif_axis_tlast`、`i_sif_axis_tvalid` |
| `i_sif_axis_*（輸入）` | `packetizer_top_inst` | sen_rx_mux_axis_* | `sen_rx_mux_axis_tdata`、`sen_rx_mux_axis_tkeep`、`sen_rx_mux_axis_tlast`、`sen_rx_mux_axis_tuser`、`sen_rx_mux_axis_tvalid` |
| `其他（輸入）` | `spi_ctrl_inst` | spi_sdio_i | `spi_sdio_i` |
| `其他（輸入）` | `uart_ctrl_inst` | i_uart_cts、i_uart_rx | `i_uart_cts`、`i_uart_rx` |
| `rx_parser` | `u_rx_ls_parser` | lsi_axis_* | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid` |
| `u_rx_ls_parser` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_rx_ls_parser` | `u_apb_intc` | APB | `m_apb_m2s` |
| `u_sys_init` | `u_apb_intc` | APB | `m_apb_m2s` |
| `u_eeprom_info` | `u_apb_intc` | APB | `m_apb_m2s` |
| `u_glb_ctrl` | `其他（輸出）` | o_gpio、o_gpio_dir | `o_gpio`、`o_gpio_dir` |
| `u_eth_pkt` | `o_hif_axis_*（輸出）` | o_hif_axis_* | `o_hif_axis_tdata`、`o_hif_axis_tkeep`、`o_hif_axis_tlast`、`o_hif_axis_tuser`、`o_hif_axis_tvalid` |
| `u_bridge_pkt_proc` | `o_sif_axis_*（輸出）` | o_sif_axis_* | `o_sif_axis_tdata`、`o_sif_axis_tkeep`、`o_sif_axis_tlast`、`o_sif_axis_tvalid` |
| `uart_ctrl_inst` | `其他（輸出）` | o_uart_busy 等 3 條 | `o_uart_busy`、`o_uart_rts`、`o_uart_tx` |
| `u_pause_gen` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_eth_pkt` | `u_rx_ls_parser` | pkt_inc | `pkt_inc` |
| `packetizer_top_inst` | `u_dp_pkt_top` | pkt_rx_axis_*<br/>＋sif_sof | `pkt_rx_axis_tdata`、`pkt_rx_axis_tkeep`、`pkt_rx_axis_tlast`、`pkt_rx_axis_tuser`、`pkt_rx_axis_tvalid`、`sif_sof` |
| `u_ptp_top` | `u_rx_ls_parser` | hsb_stat 等 4 條 | `hsb_stat`、`pps`、`ptp_nano_sec`、`ptp_sec` |
| `u_ptp_top` | `頂層 glue` | ptp_tx_axis_*<br/>＋ptp_frac_nano_sec | `ptp_frac_nano_sec`、`ptp_tx_axis_tvalid` |
| `u_ptp_top` | `其他（輸出）` | o_ptp_nanosec、o_ptp_sec | `o_ptp_nanosec`、`o_ptp_sec` |
| `u_ptp_top` | `u_ptp_hif_cdc` | ptp_nano_sec、ptp_sec | `ptp_nano_sec`、`ptp_sec` |
| `u_ptp_top` | `u_ptp_apb_cdc` | ptp_nano_sec、ptp_sec | `ptp_nano_sec`、`ptp_sec` |
| `u_ptp_apb_cdc` | `頂層 glue` | ptp_nano_sec_sync_apb 等 3 條 | `ptp_nano_sec_sync_apb`、`ptp_sec_sync_apb`、`ptp_sync_apb_valid` |
| `u_ptp_hif_cdc` | `u_rx_ls_parser` | ptp_nano_sec_sync_hif、ptp_sec_sync_hif | `ptp_nano_sec_sync_hif`、`ptp_sec_sync_hif` |
| `u_ptp_hif_cdc` | `u_dp_pkt_top` | ptp_nano_sec_sync_hif、ptp_sec_sync_hif | `ptp_nano_sec_sync_hif`、`ptp_sec_sync_hif` |
| `rx_parser` | `u_ptp_top` | ptp_rx_axis_* | `ptp_rx_axis_tdata`、`ptp_rx_axis_tkeep`、`ptp_rx_axis_tlast`、`ptp_rx_axis_tuser`、`ptp_rx_axis_tvalid` |
| `u_ptp_hif_cdc` | `頂層 glue` | ptp_sync_hif_valid | `ptp_sync_hif_valid` |
| `u_ptp_top` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser` |
| `u_eth_pkt` | `u_ptp_top` | ptp_val | `ptp_val` |
| `u_bridge_pkt_proc` | `u_routing_table` | rt_mac_addr、rt_mac_req | `rt_mac_addr`、`rt_mac_req` |
| `u_sensor_tx_pkt_proc` | `u_tx_stream_buffer` | sbuf_axis_* | `sbuf_axis_tdata`、`sbuf_axis_tkeep`、`sbuf_axis_tlast`、`sbuf_axis_tuser`、`sbuf_axis_tvalid` |
| `u_sen_rx_data_gen` | `packetizer_top_inst` | sen_rx_mux_axis_* | `sen_rx_mux_axis_tdata`、`sen_rx_mux_axis_tkeep`、`sen_rx_mux_axis_tlast`、`sen_rx_mux_axis_tuser`、`sen_rx_mux_axis_tvalid` |
| `u_axis_sif_rx_buffer` | `u_routing_table` | sif_buf_axis_* | `sif_buf_axis_tdata`、`sif_buf_axis_tkeep`、`sif_buf_axis_tlast`、`sif_buf_axis_tvalid` |
| `u_axis_sif_rx_buffer` | `u_bridge_pkt_proc` | sif_buf_axis_* | `sif_buf_axis_tdata`、`sif_buf_axis_tkeep`、`sif_buf_axis_tlast`、`sif_buf_axis_tvalid` |
| `spi_ctrl_inst` | `其他（輸出）` | o_spi_csn 等 4 條 | `o_spi_csn`、`o_spi_oen`、`o_spi_sck`、`o_spi_sdio` |
| `spi_ctrl_inst` | `u_rx_ls_parser` | event_vec | `event_vec` |
| `u_tx_stream_buffer` | `rx_parser` | stx_is_ready | `stx_is_ready` |
| `u_sys_init` | `u_eeprom_info` | sys_init_done | `sys_init_done` |
| `u_tx_stream_buffer` | `o_sif_axis_*（輸出）` | o_sif_axis_* | `o_sif_axis_tdata`、`o_sif_axis_tkeep`、`o_sif_axis_tlast`、`o_sif_axis_tuser`、`o_sif_axis_tvalid` |
| `u_tx_stream_buffer` | `u_pause_gen` | tx_pause_quanta | `tx_pause_quanta` |
| `u_tx_stream_buffer` | `頂層 glue` | tx_pause_req | `tx_pause_req` |
| `uart_ctrl_inst` | `u_rx_ls_parser` | event_vec | `event_vec` |
| `頂層 glue` | `rx_parser` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_rx_ls_parser` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_ptp_top` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_dp_pkt_top` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_pause_gen` | dev_mac_addr、host_pause_req | `dev_mac_addr`、`host_pause_req` |
| `頂層 glue` | `其他（輸出）` | i_ptp_sec、o_init_done | `i_ptp_sec`、`o_init_done` |
| `頂層 glue` | `u_init_done_sync` | init_done | `init_done` |

</details>

## 埠

<details><summary>71 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_sys_rst` | 輸入 | 1 |
| `i_apb_clk` | 輸入 | 1 |
| `o_apb_rst` | 輸出 | 1 |
| `o_apb_psel` | 輸出 | `[`REG_INST-1:0]` |
| `o_apb_penable` | 輸出 | 1 |
| `o_apb_paddr` | 輸出 | `[31:0]` |
| `o_apb_pwdata` | 輸出 | `[31:0]` |
| `o_apb_pwrite` | 輸出 | 1 |
| `i_apb_pready` | 輸入 | `[`REG_INST-1:0]` |
| `i_apb_prdata` | 輸入 | `[31:0]` |
| `i_apb_pserr` | 輸入 | `[`REG_INST-1:0]` |
| `i_mac_addr` | 輸入 | `[47:0]` |
| `i_board_sn` | 輸入 | `[55:0]` |
| `i_enum_vld` | 輸入 | 1 |
| `o_init_done` | 輸出 | 1 |
| `i_sif_rx_clk` | 輸入 | `[`SENSOR_RX_IF_INST-1:0]` |
| `o_sif_rx_rst` | 輸出 | `[`SENSOR_RX_IF_INST-1:0]` |
| `i_sif_axis_tvalid` | 輸入 | `[`SENSOR_RX_IF_INST-1:0]` |
| `i_sif_axis_tlast` | 輸入 | `[`SENSOR_RX_IF_INST-1:0]` |
| `i_sif_axis_tdata` | 輸入 | `[`DATAPATH_WIDTH-1:0]` |
| `i_sif_axis_tkeep` | 輸入 | `[`DATAKEEP_WIDTH-1:0]` |
| `i_sif_axis_tuser` | 輸入 | `[`DATAUSER_WIDTH-1:0]` |
| `o_sif_axis_tready` | 輸出 | `[`SENSOR_RX_IF_INST-1:0]` |
| `i_sif_tx_clk` | 輸入 | `[`SENSOR_TX_IF_INST-1:0]` |
| `o_sif_tx_rst` | 輸出 | `[`SENSOR_TX_IF_INST-1:0]` |
| `o_sif_axis_tvalid` | 輸出 | `[`SENSOR_TX_IF_INST-1:0]` |
| `o_sif_axis_tlast` | 輸出 | `[`SENSOR_TX_IF_INST-1:0]` |
| `o_sif_axis_tdata` | 輸出 | `[`DATAPATH_WIDTH-1:0]` |
| `o_sif_axis_tkeep` | 輸出 | `[`DATAKEEP_WIDTH-1:0]` |
| `o_sif_axis_tuser` | 輸出 | `[`DATAUSER_WIDTH-1:0]` |
| `i_sif_axis_tready` | 輸入 | `[`SENSOR_TX_IF_INST-1:0]` |
| `i_sif_event` | 輸入 | `[15:0]` |
| `i_hif_clk` | 輸入 | 1 |
| `o_hif_rst` | 輸出 | 1 |
| `i_hif_axis_tvalid` | 輸入 | `[`HOST_IF_INST-1:0]` |
| `i_hif_axis_tlast` | 輸入 | `[`HOST_IF_INST-1:0]` |
| `i_hif_axis_tdata` | 輸入 | `[`HOST_WIDTH-1:0]` |
| `i_hif_axis_tkeep` | 輸入 | `[`HOSTKEEP_WIDTH-1:0]` |
| `i_hif_axis_tuser` | 輸入 | `[`HOSTUSER_WIDTH-1:0]` |
| `o_hif_axis_tready` | 輸出 | `[`HOST_IF_INST-1:0]` |
| `o_hif_axis_tvalid` | 輸出 | `[`HOST_IF_INST-1:0]` |
| `o_hif_axis_tlast` | 輸出 | `[`HOST_IF_INST-1:0]` |
| `o_hif_axis_tdata` | 輸出 | `[`HOST_WIDTH-1:0]` |
| `o_hif_axis_tkeep` | 輸出 | `[`HOSTKEEP_WIDTH-1:0]` |
| `o_hif_axis_tuser` | 輸出 | `[`HOSTUSER_WIDTH-1:0]` |
| `i_hif_axis_tready` | 輸入 | `[`HOST_IF_INST-1:0]` |
| `o_spi_csn` | 輸出 | `[`SPI_INST-1:0]` |
| `o_spi_sck` | 輸出 | `[`SPI_INST-1:0]` |
| `i_spi_sdio` | 輸入 | `[3:0]` |
| `o_spi_sdio` | 輸出 | `[3:0]` |
| `o_spi_oen` | 輸出 | `[3:0]` |
| `i_i2c_scl` | 輸入 | `[`I2C_INST-1:0]` |
| `i_i2c_sda` | 輸入 | `[`I2C_INST-1:0]` |
| `o_i2c_scl_en` | 輸出 | `[`I2C_INST-1:0]` |
| `o_i2c_sda_en` | 輸出 | `[`I2C_INST-1:0]` |
| `o_uart_tx` | 輸出 | 1 |
| `i_uart_rx` | 輸入 | 1 |
| `o_uart_busy` | 輸出 | 1 |
| `i_uart_cts` | 輸入 | 1 |
| `o_uart_rts` | 輸出 | 1 |
| `i_gpio` | 輸入 | `[`GPIO_INST-1:0]` |
| `o_gpio` | 輸出 | `[`GPIO_INST-1:0]` |
| `o_gpio_dir` | 輸出 | `[`GPIO_INST-1:0]` |
| `o_sw_sys_rst` | 輸出 | 1 |
| `o_sw_sen_rst` | 輸出 | `[31:0]` |
| `i_ptp_clk` | 輸入 | 1 |
| `o_ptp_rst` | 輸出 | 1 |
| `o_ptp_sec` | 輸出 | `[47:0]` |
| `o_ptp_nanosec` | 輸出 | `[31:0]` |
| `i_ptp_sec` | 輸出 | `[47:0]` |
| `i_ptp_nanosec` | 輸入 | `[31:0]` |

</details>
