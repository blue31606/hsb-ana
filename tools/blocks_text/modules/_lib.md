本章是 `lib_axis/`（18 個檔案，3749 行）與 `misc/`（21 個檔案，2763 行）的目錄。每個元件列出功能、主要參數與使用位置。重要的元件另有詳細說明。

原始碼：[`lib_axis/`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/tree/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis)、[`misc/`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/tree/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc)

### AXIS 元件（`lib_axis`）

| 元件 | 行數 | 功能 | 使用位置 |
|---|---|---|---|
| [`axis_buffer`](@/lib/axis_buffer.md#axis_buffer) | 534 | FIFO：單/雙時脈、寬度轉換、整包放行 | 幾乎所有路徑 |
| [`axis_to_vec`](@/lib/axis_to_vec.md#axis_to_vec) | 195 | 收封包前 N bit 成一個向量 | `rx_parser`、`ptp_ingress`、`bootp`、`routing_table`、`arp_ping_pkt_proc` |
| `vec_to_axis` | 151 | 把向量當成一個封包送出，可補到 `PADDED_WIDTH` | `bootp`、`ecb_rdwr_ctrl`、`ctrl_bus_evt_int`、`pause_gen`、`roce_ack`、`arp_ping_pkt_proc` |
| `vec_to_axis_dyn_len` | 120 | 同上，長度由輸入決定 | `ptp_egress` |
| [`axis_drop`](@/lib/axis_drop.md#axis_drop) | 175 | 去掉封包開頭 N bit 並重新對齊 | `sensor_tx_pkt_proc`、`ptp_ingress`、`roce_icrc` |
| [`axis_drop_tail`](@/lib/axis_drop_tail.md#axis_drop_tail) | 171 | 去掉封包尾端 N bit | `sensor_tx_pkt_proc` |
| [`axis_insert`](@/lib/axis_insert.md#axis_insert) | 324 | 在固定 offset 插入 N bit（可逐封包啟用） | `eth_pkt`（VLAN） |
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
| FIFO | [`sc_fifo`](@/lib/sc_fifo.md#sc_fifo) | 210 | 單時脈 FIFO，暫存輸出 | 多處 |
| | `dc_fifo_generic` | 398 | 雙時脈 FIFO，Gray code 指標，含 reset 握手 | `dc_fifo_stub` |
| | `dc_fifo_stub` | 88 | `dc_fifo_generic` 的包裝，**預留給廠商替換成原生 FIFO** | `axis_buffer`、`axis_buffer_tx`、`streaming_cdc` |
| | `reg_fifo` | 98 | 暫存器實作的小 FIFO | `ctrl_bus_evt_fsm`、`dp_pkt_ts`、`roce_icrc` |
| | `str_fwd_fifo` | 125 | store-and-forward FIFO | **未使用**（[NT-12](@/system/issues.md)） |
| CDC | [`data_sync`](@/system/cdc.md#cdc-元件) | 62 | N 級同步器（每 bit 獨立） | 多處 |
| | [`pulse_sync`](@/system/cdc.md#cdc-元件) | 100 | 單拍脈衝跨時脈（toggle 方式） | `packetizer_top`、`ptp_top`、`virtual_port` 等 |
| | [`reg_cdc`](@/system/cdc.md#cdc-元件) | 88 | 多 bit 暫存器跨時脈（4 相握手） | `s_apb_reg`、`ptp_dly`、`bootp` 等 |
| | [`streaming_cdc`](@/system/cdc.md#cdc-元件) | 151 | 連續變化的值跨時脈（PTP 時間） | `HOLOLINK_top` |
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

## 注意事項

### NT-12

**註**｜`axis_demux`、`comparator`、`debouncer`、`str_fwd_fifo` 沒有被引用；`dc_fifo` AUTO RAM 判斷條件前後不一致

- 模組：`lib`
