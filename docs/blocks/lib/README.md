# 共用元件（lib）

[← top view](../README.md)

`lib_axis/`、`lib_apb/`、`misc/` 底下的元件，以及被兩個以上頂層模組用到的模組。

| Module | 分類 | 原始碼 |
|---|---|---|
| [`data_sync`](data_sync.md) | 時間・同步・reset | [`fpga/nv_hsb_ip/misc/data_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv) |
| [`apb_intc_top`](apb_intc_top.md) | 控制・暫存器（APB） | [`fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv) |
| [`streaming_cdc`](streaming_cdc.md) | 時間・同步・reset | [`fpga/nv_hsb_ip/misc/streaming_cdc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv) |
| [`axis_buffer`](axis_buffer.md) | 緩衝・記憶體 | [`fpga/nv_hsb_ip/lib_axis/axis_buffer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv) |
| [`axis_checker`](axis_checker.md) | 測試・資料產生 | [`fpga/nv_hsb_ip/lib_axis/axis_checker.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_checker.sv) |
| [`reset_sync`](reset_sync.md) | 時間・同步・reset | [`fpga/nv_hsb_ip/misc/reset_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv) |
| [`s_apb_reg`](s_apb_reg.md) | 控制・暫存器（APB） | [`fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv) |
| [`reg_cdc`](reg_cdc.md) | 時間・同步・reset | [`fpga/nv_hsb_ip/misc/reg_cdc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv) |
| [`axis_to_vec`](axis_to_vec.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv) |
| [`sc_fifo`](sc_fifo.md) | 緩衝・記憶體 | [`fpga/nv_hsb_ip/misc/sc_fifo.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv) |
| [`vec_to_axis`](vec_to_axis.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv) |
| [`s_apb_ram`](s_apb_ram.md) | 控制・暫存器（APB） | [`fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv) |
| [`roce_icrc`](roce_icrc.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/roce/roce_icrc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv) |
| [`axis_drop`](axis_drop.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_drop.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop.sv) |
| [`axis_mask`](axis_mask.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_mask.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv) |
| [`axis_reg`](axis_reg.md) | 緩衝・記憶體 | [`fpga/nv_hsb_ip/lib_axis/axis_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv) |
| [`lfsr_hc`](lfsr_hc.md) | 測試・資料產生 | [`fpga/nv_hsb_ip/roce/lfsr_hc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv) |
| [`reg_fifo`](reg_fifo.md) | 控制・暫存器（APB） | [`fpga/nv_hsb_ip/misc/reg_fifo.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_fifo.sv) |
| [`axis_ftr`](axis_ftr.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_ftr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv) |
| [`axis_remove`](axis_remove.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_remove.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv) |
| [`axis_arb`](axis_arb.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv) |
| [`rrarb`](rrarb.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/misc/rrarb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv) |
| [`priority_arb`](priority_arb.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/misc/priority_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv) |
| [`pulse_sync`](pulse_sync.md) | 時間・同步・reset | [`fpga/nv_hsb_ip/misc/pulse_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv) |
| [`cdc_reset_handshake`](cdc_reset_handshake.md) | 時間・同步・reset | [`fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv) |
| [`axis_hdr`](axis_hdr.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_hdr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv) |
| [`m_apb_reg`](m_apb_reg.md) | 控制・暫存器（APB） | [`fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv) |
| [`moving_avg`](moving_avg.md) | 時間・同步・reset | [`fpga/nv_hsb_ip/misc/moving_avg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv) |
| [`vec_to_axis_dyn_len`](vec_to_axis_dyn_len.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv) |
| [`axis_insert`](axis_insert.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_insert.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv) |
| [`dp_ram`](dp_ram.md) | 緩衝・記憶體 | [`fpga/nv_hsb_ip/misc/dp_ram.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv) |
| [`edge_to_pulse`](edge_to_pulse.md) | 時間・同步・reset | [`fpga/nv_hsb_ip/misc/edge_to_pulse.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/edge_to_pulse.sv) |
| [`cam`](cam.md) | 周邊介面 | [`fpga/nv_hsb_ip/misc/cam.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv) |
| [`axis_drop_tail`](axis_drop_tail.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv) |
| [`axis_gearbox`](axis_gearbox.md) | 封包資料路徑 | [`fpga/nv_hsb_ip/lib_axis/axis_gearbox.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_gearbox.sv) |
| [`dc_fifo_stub`](dc_fifo_stub.md) | 緩衝・記憶體 | [`fpga/nv_hsb_ip/misc/dc_fifo_stub.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv) |
| [`dc_fifo_generic`](dc_fifo_generic.md) | 緩衝・記憶體 | [`fpga/nv_hsb_ip/misc/dc_fifo_generic.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv) |
| [`apb_switch`](apb_switch.md) | 控制・暫存器（APB） | [`fpga/nv_hsb_ip/lib_apb/apb_switch.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv) |
| [`apb_ff`](apb_ff.md) | 控制・暫存器（APB） | [`fpga/nv_hsb_ip/lib_apb/apb_ff.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv) |

## 說明

本章是 `lib_axis/`（18 個檔案，3749 行）與 `misc/`（21 個檔案，2763 行）的目錄。每個元件列出功能、主要參數與使用位置。重要的元件另有詳細說明。

原始碼：[`lib_axis/`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/tree/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis)、[`misc/`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/tree/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc)

### AXIS 元件（`lib_axis`）

| 元件 | 行數 | 功能 | 使用位置 |
|---|---|---|---|
| [`axis_buffer`](../lib/axis_buffer.md#axis_buffer) | 534 | FIFO：單/雙時脈、寬度轉換、整包放行 | 幾乎所有路徑 |
| [`axis_to_vec`](../lib/axis_to_vec.md#axis_to_vec) | 195 | 收封包前 N bit 成一個向量 | `rx_parser`、`ptp_ingress`、`bootp`、`routing_table`、`arp_ping_pkt_proc` |
| `vec_to_axis` | 151 | 把向量當成一個封包送出，可補到 `PADDED_WIDTH` | `bootp`、`ecb_rdwr_ctrl`、`ctrl_bus_evt_int`、`pause_gen`、`roce_ack`、`arp_ping_pkt_proc` |
| `vec_to_axis_dyn_len` | 120 | 同上，長度由輸入決定 | `ptp_egress` |
| [`axis_drop`](../lib/axis_drop.md#axis_drop) | 175 | 去掉封包開頭 N bit 並重新對齊 | `sensor_tx_pkt_proc`、`ptp_ingress`、`roce_icrc` |
| [`axis_drop_tail`](../lib/axis_drop_tail.md#axis_drop_tail) | 171 | 去掉封包尾端 N bit | `sensor_tx_pkt_proc` |
| [`axis_insert`](../lib/axis_insert.md#axis_insert) | 324 | 在固定 offset 插入 N bit（可逐封包啟用） | `eth_pkt`（VLAN） |
| `axis_remove` | 425 | 在固定 offset 移除 N bit | `rx_parser`（VLAN） |
| `axis_hdr` | 263 | 在封包前加 header | `rx_ls_parser` |
| `axis_ftr` | 185 | 在封包後加 footer | `roce_icrc`（ICRC） |
| `axis_mask` | 123 | 對封包前 N bit 做 OR / AND 遮罩 | `roce_icrc`、`bridge_pkt_proc` |
| `axis_packer` | 123 | 把 `tkeep` 不滿的 beat 壓緊成連續資料 | 板級 MIPI 接收（`mipi_bridge`、`mipi_cam_rcvr`） |
| `axis_gearbox` | 345 | 寬度轉換，比例必須是整數 | `axis_buffer`、`axis_buffer_tx` |
| `axis_arb` | 168 | 封包級仲裁（`ROUND_ROBIN` / `PRIORITY`），可選 skid / 暫存 | `eth_pkt`、`rx_ls_parser` |
| `axis_reg` | 104 | AXIS 暫存級，`SKID = 1` 時為 skid buffer | 多處 |
| `axis_checker` | 126 | 斷言：`tvalid` 時資料穩定、`tlast` 規則、封包長度（`ASSERT_ON` 時） | `HOLOLINK_top`、`eth_pkt`、`dp_pkt_top`、`ptp_*` |
| `axis_demux` | 136 | 依 index 分流 | **未使用** |
| `axis_pkg` | 81 | package：host / sensor 寬度的 byte 反轉（`*_end_swap`）、one-hot 與十進位互轉函式 | `rx_parser`、`rx_ls_parser`、`arp_ping_pkt_proc`、`ptp_ingress`、`data_gen`、`ram_player`、`tx_stream_buffer`、`roce_ack` |

### 其他元件（`misc`）

| 類別 | 元件 | 行數 | 功能 | 使用位置 |
|---|---|---|---|---|
| FIFO | [`sc_fifo`](../lib/sc_fifo.md#sc_fifo) | 210 | 單時脈 FIFO，暫存輸出 | 多處 |
| | `dc_fifo_generic` | 398 | 雙時脈 FIFO，Gray code 指標，含 reset 握手 | `dc_fifo_stub` |
| | `dc_fifo_stub` | 88 | `dc_fifo_generic` 的包裝，**預留給廠商替換成原生 FIFO** | `axis_buffer`、`axis_buffer_tx`、`streaming_cdc` |
| | `reg_fifo` | 98 | 暫存器實作的小 FIFO | `ctrl_bus_evt_fsm`、`dp_pkt_ts`、`roce_icrc` |
| | `str_fwd_fifo` | 125 | store-and-forward FIFO | **未使用**（[NT-12](../system/issues.md)） |
| CDC | [`data_sync`](../system/cdc.md#cdc-元件) | 62 | N 級同步器（每 bit 獨立） | 多處 |
| | [`pulse_sync`](../system/cdc.md#cdc-元件) | 100 | 單拍脈衝跨時脈（toggle 方式） | `packetizer_top`、`ptp_top`、`virtual_port` 等 |
| | [`reg_cdc`](../system/cdc.md#cdc-元件) | 88 | 多 bit 暫存器跨時脈（4 相握手） | `s_apb_reg`、`ptp_dly`、`bootp` 等 |
| | [`streaming_cdc`](../system/cdc.md#cdc-元件) | 151 | 連續變化的值跨時脈（PTP 時間） | `HOLOLINK_top` |
| | `cdc_reset_handshake` | 141 | 確認兩端都完成 reset 才允許傳輸 | `dc_fifo_generic`、`pulse_sync` |
| Reset | `reset_sync` | 61 | 非同步施加、同步釋放 | `reset_gen`、板級 |
| | `rst_pb_debounce` | 52 | 按鈕 reset 去彈跳 | 板級 |
| 仲裁 | `rrarb` | 251 | Round-robin（8 個一組分層），可選 sticky | `apb_switch`、`axis_arb`、`dp_pkt_top`、`routing_table`、`bridge_pkt_proc` |
| | `priority_arb` | 92 | 固定優先權（0 最高），sticky | `axis_arb`、`ctrl_bus_evt_fsm`、`dp_pkt_ts` |
| 記憶體 | `dp_ram` | 158 | 雙埠 RAM（`SIMPLE` / `TRUE`） | `i2c_ctrl_fsm`、`spi_ctrl_fsm`、`dp_pkt_ts`、`imu` |
| | `cam` | 115 | 平行比對 CAM | `routing_table` |
| 其他 | `moving_avg` | 155 | 2^n 筆移動平均 | `ptp_calc` |
| | `edge_to_pulse` | 80 | 邊緣轉脈衝 | `uart_ctrl_fsm` |
| | `glitch_filter` | 73 | 同步器 + 可設定長度的濾波 | 板級 |
| | `debouncer`、`comparator` | 62、203 | | **未使用** |

---
