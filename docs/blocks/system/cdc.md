# 跨時脈（CDC）元件

[← top view](../README.md)

**各元件的運作見各自的頁面**：[`dc_fifo_generic`](../lib/dc_fifo_generic.md)、[`streaming_cdc`](../lib/streaming_cdc.md)、[`reg_cdc`](../lib/reg_cdc.md)、[`data_sync`](../lib/data_sync.md)、[`pulse_sync`](../lib/pulse_sync.md)、[`cdc_reset_handshake`](../lib/cdc_reset_handshake.md)。

## HSB 中的使用位置

依 [overview §跨時脈地圖](../system/overview.md#跨時脈地圖) 列出的每個跨時脈點：

| 位置 | 元件 | RTL 的做法 |
|---|---|---|
| VP FIFO、`axis_buffer_tx`、`ptp_ingress` | `dc_fifo` | Gray code 指標的雙時脈 FIFO |
| PTP 時間 → HIF / APB | `streaming_cdc` | 相位累加器控制寫入速率的串流 FIFO |
| `s_apb_reg` 控制暫存器 | `reg_cdc` | 每個暫存器一組四相握手；`apb_switch` 每筆存取後有 10 拍 `DELAY` |
| `ptp_dly` 送出欄位、`bootp` PPS + 時間 | `reg_cdc` | 每秒或每個 Sync 一次 |
| ECB `cmd_addr` / `cmd_rddata` | `data_sync`（32 bit） | 資料在控制訊號同步之前固定 |
| ECB `cmd_dout` | **無** | 資料在 `apb_send_cmd` 拉高前由 HIF 端固定，APB 端在握手後取用 |
| ECB `ecb_wr`（決定 APB 端的 `cmd_wren`） | **無** | 由 HIF 端鎖住的指令解碼，在 `apb_send_cmd` 前固定（[ecb_rdwr_ctrl.sv#L451–L455](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L451-L455)） |
| `s_apb_ram` 位址、資料、位址錯誤旗標 | `data_sync`（只同步 `reg_wren` / `reg_rden`） | 資料在 APB 端固定，`pclk` 端在同步後的 enable 下取用（[s_apb_ram.sv#L107–L137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L107-L137)） |
| packetizer RAM 寫入 | `data_sync`（單拍脈衝，取下降緣） | APB 端一拍寬的寫入脈衝經同步器送到 SIF 時脈 |
| packetizer SOF、VP 0 結尾、`axis_buffer_tx` 封包計數、PTP TX 時間戳 | `pulse_sync` | toggle 式脈衝同步，一個 frame / 封包一次 |
| `hsb_stat`（8 bit） | `data_sync` | 逐 bit 同步 |
| `ctrl_bus_evt_int` 的 24-bit `timeout` 等設定 | `data_sync` | 逐 bit 同步的準靜態設定 |
| `init_done`、EEPROM IP valid | `data_sync` | 單 bit；IP 值本身不經同步器，只同步 valid |
