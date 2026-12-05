# `data_sync`

位置：[`HOLOLINK_top`](../README.md) › **`data_sync`**（`u_init_done_sync`）

原始碼：[`fpga/nv_hsb_ip/misc/data_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv)（63 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![data_sync block view](data_sync.svg)](data_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](data_sync-logic.md) | 每一個 bit 一條 `SYNC_DEPTH` 級的移位暫存器（`filter_pipe`）… |

## 說明

[data_sync.sv#L18–L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L18-L62)：每個 bit 一條 `SYNC_DEPTH`（預設 2）級的移位暫存器，加上 `ASYNC_REG`、`DONT_TOUCH`、`syn_preserve` 等屬性，讓合成工具把同步鏈放在一起、不做最佳化。`RST_SYNC = "TRUE"` 用同步 reset，否則非同步 reset。

**使用條件**：每個 bit 各自同步，多 bit 匯流排在變化的瞬間，目的端可能看到新舊混合的值。只有以下情況安全：單 bit；各 bit 意義獨立；Gray code；或資料在另一個已同步的控制訊號之前就固定（「資料先固定、控制後同步」）。

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `sync_in` | 輸入 | `[DATA_WIDTH-1:0]` |
| `sync_out` | 輸出 | `[DATA_WIDTH-1:0]` |

## 被誰使用

- [`bootp`](../rx_ls_parser/bootp.md)：`u_hsb_stat_sync`
- [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)：`data_glitch_filter`、`fsm_timeout_sync_inst`、`timeout_sync_inst`、`evt_vec_timeout_sync_inst`
- [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)：`u_apb_stat_sync`、`u_apb_ctrl_sync`、`u_rddata_sync`、`u_cmd_addr_sync`
- [`s_apb_ram`](s_apb_ram.md)：`u_wr_en_sync`、`u_rd_en_sync`、`u_rdy_sync`
- [`axis_buffer`](axis_buffer.md)：`u_pkt_cnt_sync`
- [`cdc_reset_handshake`](cdc_reset_handshake.md)：`dst_ack_to_src_sync`、`dst_ready_to_src_sync`、`src_ready_to_dst_sync`
- [`dc_fifo_generic`](dc_fifo_generic.md)：`rd_ptr_sync_inst`、`wr_ptr_sync_inst`、`rd_ptr_sync_inst`、`wr_ptr_sync_inst`
- [`pulse_sync`](pulse_sync.md)：`src_pulse_to_dst_sync`
- [`streaming_cdc`](streaming_cdc.md)：`u_dst_ready_sync`
- [`packetizer_top`](../packetizer_top/README.md)：`u_wr_en_sync`
- [`tx_stream_buffer`](../tx_stream_buffer/README.md)：`u_afull_seen_sync`、`u_dbg_en_sync`
- [`HOLOLINK_top`](../README.md)：`u_init_done_sync`、`u_eeprom_ip_addr_vld_sync`
