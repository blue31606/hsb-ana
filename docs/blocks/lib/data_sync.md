# `data_sync`

位置：[`HOLOLINK_top`](../README.md) › **`data_sync`**（`u_init_done_sync`）

原始碼：[`fpga/nv_hsb_ip/misc/data_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv)（63 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![data_sync block view](data_sync.svg)](data_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](data_sync-logic.md) | 每一個 bit 一條 `SYNC_DEPTH` 級的移位暫存器（`filter_pipe`）… |

## 說明

[data_sync.sv#L18–L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L18-L62)：每個 bit 一條 `SYNC_DEPTH`（預設 2）級的移位暫存器，加上 `ASYNC_REG`、`DONT_TOUCH`、`syn_preserve` 等屬性，讓合成工具把同步鏈放在一起、不做最佳化。`RST_SYNC = "TRUE"` 用同步 reset，否則非同步 reset。

每個 bit 各自同步；多 bit 值在變化的那一拍，目的端各 bit 可能在不同拍更新。

## 運作

每一個 bit 一條 `SYNC_DEPTH` 級的移位暫存器（`filter_pipe`），輸出取最後一級：標準的多級正反器同步器，給慢變化的單 bit 準靜態訊號跨時脈用。依參數有同步 reset 與非同步 reset 兩種寫法，reset 值是 `RESET_VALUE`。多 bit 值經過時各 bit 可能在不同拍到達。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `1` |  |
| `RESET_VALUE` | `1'b0` |  |
| `SYNC_DEPTH` | `2` |  |
| `RST_SYNC` | `"TRUE"` | "TRUE"\|"FALSE" |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `RST_SYNC`

| 值 | RTL 行為 |
|---|---|
| `"TRUE"` | 同步器暫存器使用同步 reset：`always @(posedge clk)` 內判斷 `rst`。 |
| 其他（`"FALSE"`） | 非同步 reset：`always @(posedge clk or posedge rst)`。 |

兩者都是 `SYNC_DEPTH` 級移位，reset 值為 `RESET_VALUE`。

只有宣告、assign 或 always 的分支：

- `RST_SYNC == "TRUE"`：[L34–L46](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L34-L46)
- 以上條件都不成立（`else`）：[L47–L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L47-L59)

設定值：

- `RST_SYNC` 預設 `"TRUE"`
- `bootp` 的 `u_hsb_stat_sync` 傳入 `"TRUE"`
- `dc_fifo_generic` 的 `rd_ptr_sync_inst` 傳入 `RST_SYNC`
- `dc_fifo_generic` 的 `wr_ptr_sync_inst` 傳入 `RST_SYNC`
- `dc_fifo_generic` 的 `rd_ptr_sync_inst` 傳入 `RST_SYNC`
- `dc_fifo_generic` 的 `wr_ptr_sync_inst` 傳入 `RST_SYNC`
- `streaming_cdc` 的 `u_dst_ready_sync` 傳入 `"TRUE"`

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`bootp`](../rx_ls_parser/bootp.md) | [`u_hsb_stat_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L366) | `DATA_WIDTH = 8`、`RST_SYNC = "TRUE"` |
| [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md) | [`data_glitch_filter`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L91) | `DATA_WIDTH = W_EVENT` |
| [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md) | [`fsm_timeout_sync_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L167) | `DATA_WIDTH = 2` |
| [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md) | [`timeout_sync_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L253) | `DATA_WIDTH = 24` |
| [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md) | [`evt_vec_timeout_sync_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L262) | `DATA_WIDTH = W_EVENT_IDX` |
| [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md) | [`u_apb_stat_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L655) | `DATA_WIDTH = 2`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md) | [`u_apb_ctrl_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L666) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md) | [`u_rddata_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L677) | `DATA_WIDTH = 32`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md) | [`u_cmd_addr_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L688) | `DATA_WIDTH = 32`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`s_apb_ram`](s_apb_ram.md) | [`u_wr_en_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L112) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`s_apb_ram`](s_apb_ram.md) | [`u_rd_en_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L123) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`s_apb_ram`](s_apb_ram.md) | [`u_rdy_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L145) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 3` |
| [`axis_buffer`](axis_buffer.md) | [`u_pkt_cnt_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L305) | `DATA_WIDTH = PKT_CNT_WIDTH`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`cdc_reset_handshake`](cdc_reset_handshake.md) | [`dst_ack_to_src_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L66) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`cdc_reset_handshake`](cdc_reset_handshake.md) | [`dst_ready_to_src_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L77) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`cdc_reset_handshake`](cdc_reset_handshake.md) | [`src_ready_to_dst_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L113) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b1`、`SYNC_DEPTH = 2` |
| [`dc_fifo_generic`](dc_fifo_generic.md) | [`rd_ptr_sync_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L213) | `DATA_WIDTH = ADDR_WIDTH`、`SYNC_DEPTH = SYNC_DEPTH`、`RST_SYNC = RST_SYNC` |
| [`dc_fifo_generic`](dc_fifo_generic.md) | [`wr_ptr_sync_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L224) | `DATA_WIDTH = ADDR_WIDTH`、`SYNC_DEPTH = SYNC_DEPTH`、`RST_SYNC = RST_SYNC` |
| [`dc_fifo_generic`](dc_fifo_generic.md) | [`rd_ptr_sync_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L236) | `DATA_WIDTH = ADDR_WIDTH`、`SYNC_DEPTH = SYNC_DEPTH`、`RST_SYNC = RST_SYNC` |
| [`dc_fifo_generic`](dc_fifo_generic.md) | [`wr_ptr_sync_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L247) | `DATA_WIDTH = ADDR_WIDTH`、`SYNC_DEPTH = SYNC_DEPTH`、`RST_SYNC = RST_SYNC` |
| [`pulse_sync`](pulse_sync.md) | [`src_pulse_to_dst_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L77) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`streaming_cdc`](streaming_cdc.md) | [`u_dst_ready_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L103) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`、`RST_SYNC = "TRUE"` |
| [`packetizer_top`](../packetizer_top/README.md) | [`u_wr_en_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L159) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 3` |
| [`tx_stream_buffer`](../tx_stream_buffer/README.md) | [`u_afull_seen_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L139) | `DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2` |
| [`tx_stream_buffer`](../tx_stream_buffer/README.md) | [`u_dbg_en_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L330) | `DATA_WIDTH = 1` |
| [`HOLOLINK_top`](../README.md) | [`u_init_done_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L583) | （全部預設） |
| [`HOLOLINK_top`](../README.md) | [`u_eeprom_ip_addr_vld_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L886) | （全部預設） |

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
