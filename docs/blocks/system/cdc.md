# 跨時脈（CDC）元件與使用檢查

[← top view](../README.md)

### CDC 元件

分析深度：本節六個元件逐行。

#### HSB 中的使用檢查

依 [overview §跨時脈地圖](../system/overview.md#跨時脈地圖) 列出的每個跨時脈點，對照上面的使用條件：

| 位置 | 元件 | 條件是否成立 |
|---|---|---|
| VP FIFO、`axis_buffer_tx`、`ptp_ingress` | `dc_fifo` | ✓ 標準 Gray code FIFO |
| PTP 時間 → HIF / APB | `streaming_cdc` | ✓；有固定延遲（見上） |
| `s_apb_reg` 控制暫存器 | `reg_cdc` | ✓ 前提是同一暫存器的寫入間隔大於握手時間（`apb_switch` 的 10 拍延遲保證） |
| `ptp_dly` 送出欄位、`bootp` PPS + 時間 | `reg_cdc` | ✓ 每秒或每個 Sync 一次 |
| ECB `cmd_addr` / `cmd_rddata` | `data_sync`（32 bit） | ✓ 資料先固定、控制後同步 |
| ECB `cmd_dout` | **無** | 依賴時序：資料在 `apb_send_cmd` 前固定。需要合成約束 |
| ECB `ecb_wr`（決定 APB 端的 `cmd_wren`） | **無** | 同 `cmd_dout`：由 HIF 端鎖住的指令解碼，在 `apb_send_cmd` 前固定（[ecb_rdwr_ctrl.sv#L451–L455](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L451-L455)）。需要合成約束 |
| `s_apb_ram` 位址、資料、位址錯誤旗標 | `data_sync`（只同步 `reg_wren` / `reg_rden`） | ✓ 與 `s_apb_reg` 相同：資料在 APB 端先固定，`pclk` 端只在同步後的 enable 下使用（[s_apb_ram.sv#L107–L137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L107-L137)） |
| `delayed_io` 設定與狀態 | 一級暫存器 | ✗ 見 [ref_design 注意事項 5](../system/ref_design.md)；CPNX100 兩個時脈相同，不受影響 |
| packetizer RAM 寫入 | `data_sync`（單拍脈衝，取下降緣） | 條件：SIF RX 時脈不慢於 APB 時脈，否則脈衝可能取樣不到 |
| packetizer SOF、VP 0 結尾、`axis_buffer_tx` 封包計數、PTP TX 時間戳 | `pulse_sync` | ✓ 事件間隔遠大於同步延遲（一個 frame / 封包一次） |
| `hsb_stat`（8 bit） | `data_sync` | 各 bit 意義獨立，短暫混合值只影響一次 BOOTP 的內容 |
| `ctrl_bus_evt_int` 的 24-bit `timeout` 等設定 | `data_sync` | 準靜態設定，改寫瞬間可能短暫看到混合值 |
| `init_done`、EEPROM IP valid | `data_sync` | ✓ 單 bit；IP 本身只同步 valid，資料視為靜態 |

`tools/scan_cdc.py` 在每個檔案內找「A 時脈的暫存器（含經過 `assign` / `always_comb` 的組合邏輯）被 B 時脈的 `always_ff` 讀取」：115 個檔案中有 8 個檔案內部有跨時脈，共 23 處；5 處是同步器或準靜態設定（依名稱判斷），其餘 18 處逐一讀過（`tools/reviewed.txt`），全部落在上表或屬於 RAM / FIFO 的記憶體陣列，沒有新的問題（R）。跨模組（經由埠）的跨時脈由 `tools/scan_cdc_ports.py` 檢查：它由下而上為每個模組整理「哪些輸入是時脈、每個輸出在哪個時脈上暫存、每個輸入被哪個時脈取樣」，再在父模組比對實例輸入的來源時脈與取樣時脈，同步器、雙時脈 FIFO 與 `s_apb_reg` / `s_apb_ram` 不算。結果 13 處：7 處是 EEPROM 提供、`init_done` 前就固定的 MAC / IP / enumeration 資料（上表最後一列）；6 處是 CPNX100 與 NV MIPI 板級的 I2C / SPI 輸入在 `hif_clk` 上同步、卻由 APB 時脈的控制器取樣（[PE-17](../system/issues.md)）。這個掃描也找出 `event_vec` 與 `hsb_stat` 雖然跨時脈，但在 `ctrl_bus_evt_int`、`bootp` 內都有 `data_sync`（R）。
