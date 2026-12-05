# `bootp`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **`bootp`**（`u_bootp`）

原始碼：[`fpga/nv_hsb_ip/bootp/bootp.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv)（482 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![bootp block view](bootp.svg)](bootp.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](bootp-logic.md) | 開機時主動宣告自己、並取得 IP 位址。 |

## 說明

### `bootp`

HSB 用 BOOTP 格式向 host 宣告自己，host 軟體的 `Enumerator` 收這些封包來找裝置。

#### 傳送

- 狀態機（[bootp.sv#L258–L302](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L258-L302)）：`IDLE` 等 `i_init` → `BOOTP_REQ` 觸發一個封包 → `BOOTP_WAIT` 等送完、換下一個 host 埠 → `BOOTP_RPT`。一輪（所有 host 埠各一次）還沒送完時立即送下一個；一輪送完後等下一個 PPS（`ptp_sync_vld` 是 PPS 經 `reg_cdc` 的結果）。PTP 計時器即使沒有同步也會自由執行、產生 PPS，所以 BOOTP 一定每秒重送。
- 每輪結束 `psn` 加 1。
- 目的：廣播 MAC / IP，UDP 12268 → 12267。
- BOOTP 本體 300 byte（`pld = 0x12C`）：op = 1、htype 1、hlen 6、xid = host 埠號、secs = PTP 秒的低 16 bit、**ciaddr = 這個埠目前的 IP**、chaddr = 本機 MAC（[bootp.sv#L236–L252](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L236-L252)）。vendor 欄位（[L344–L375](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L344-L375)）：

| 欄位 | 內容 |
|---|---|
| tag | `0xE0`、長度、`"NVDA"`、埠號、enumeration 版本 2 |
| backward compat rev | `HOLOLINK_BACKWARD_COMPAT_REV`（0x2603） |
| UUID | `HOLOLINK_def.svh` 的 `UUID` |
| 封包計數 | 這個 host 埠送出的封包數（24 bit，來自 `eth_pkt.o_pkt_inc`） |
| enumeration 資料 | board 版本、SN、HSB 版本等（`i_enum_data`） |
| PTP 時間 | |
| PSN | BOOTP 輪次 |
| `hsb_stat` | `[0]` = DPLL 啟用後收到 Sync（`ptp_top.o_ptp_en_sync_rx`） |

#### 接收

`rx_parser` 把 dest MAC = 本機、UDP dest 埠 = 12268 的封包歸為 BOOTP（不檢查 dest IP，因為 HSB 此時可能還沒有正確的 IP）。`bootp` 的輸入 `tready` 固定為 1；收到 op = 2（BOOTP reply）時，**不檢查 xid 或 chaddr**，直接取 byte 58–61（BOOTP `yiaddr`）當作收到它的 host 埠的 IP（[L454–L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L454-L460)）。

IP 來源：reset 時是預設 `192.168.0.2 + k`；之後**最後發生的事件勝出**：BOOTP reply 更新收到 reply 的那個 host 埠，EEPROM `ip_addr_vld` 上升緣更新所有埠（host 埠 k 用 EEPROM IP + k）。兩者在同一拍發生時 BOOTP reply 優先（[bootp.sv#L454–L466](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L454-L466)）。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `IP_DEFAULT` | `0` |  |
| `AXI_DWIDTH` | `64` |  |
| `ENUM_DWIDTH` | `296` |  |
| `NUM_HOST` | `1` |  |
| `UUID` | `128'h0000_0000_0000_0000_0060_0DCA_FEC0_FFEE` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_ls_parser`](README.md) | [`u_bootp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L269) | `IP_DEFAULT = 32'hC0A80002`、`AXI_DWIDTH = AXI_LS_DWIDTH`、`ENUM_DWIDTH = ENUM_DWIDTH`、`NUM_HOST = NUM_HOST`、`UUID = UUID` |

## 注意事項

### CP-4

**低**｜任何送到 UDP 12268 的 BOOTP reply 都會改 IP，沒有 xid / chaddr 檢查

- 觸發條件：網路上有其他 BOOTP server 或惡意封包
- 確認方法：R
- 建議修正：比對 xid 與 chaddr

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_ctrl_cdc_apb` | [`reg_cdc`](../lib/reg_cdc.md) |  | [L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L147-L150) |
| `bootp_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) |  | [L317](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L317-L321) |
| `u_hsb_stat_sync` | [`data_sync`](../lib/data_sync.md) |  | [L363](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L363-L366) |
| `bootp_vend_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) |  | [L377](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L377-L381) |
| `axis_to_ciaddr` | [`axis_to_vec`](../lib/axis_to_vec.md) |  | [L424](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L424-L427) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `bootp_to_axis` | `本層邏輯` | axis_*、axis_is_busy_* | `axis_is_busy`、`axis_tuser` |
| `bootp_to_axis` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tvalid` |
| `bootp_to_axis` | `bootp_vend_to_axis` | axis_* | `axis_tlast` |
| `bootp_vend_to_axis` | `本層邏輯` | axis_vend_*、axis_vend_is_busy_* | `axis_vend_is_busy`、`axis_vend_tuser` |
| `bootp_vend_to_axis` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `axis_to_ciaddr` | `本層邏輯` | bootp_hdr、bootp_hdr_valid | `bootp_hdr`、`bootp_hdr_valid` |
| `u_hsb_stat_sync` | `bootp_vend_to_axis` | bootp_vend_data | `bootp_vend_data` |
| `i_axis_*（輸入）` | `axis_to_ciaddr` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tvalid` |
| `i_axis_*（輸入）` | `本層邏輯` | i_axis_* | `i_axis_tuser` |
| `其他（輸入）` | `bootp_vend_to_axis` | bootp_vend_data | `bootp_vend_data` |
| `其他（輸入）` | `本層邏輯` | i_dev_mac_addr 等 5 條 | `i_dev_mac_addr`、`i_eeprom_ip_addr`、`i_eeprom_ip_addr_vld`、`i_init`、`i_pkt_inc` |
| `其他（輸入）` | `u_hsb_stat_sync` | i_hsb_stat | `i_hsb_stat` |
| `其他（輸入）` | `u_ctrl_cdc_apb` | i_pps、i_ptp | `i_pps`、`i_ptp` |
| `u_ctrl_cdc_apb` | `bootp_vend_to_axis` | bootp_vend_data | `bootp_vend_data` |
| `u_ctrl_cdc_apb` | `本層邏輯` | ptp_sync_vld | `ptp_sync_vld` |
| `本層邏輯` | `bootp_to_axis` | axis_data_*<br/>＋trigger | `axis_data`、`trigger` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tuser` |
| `本層邏輯` | `其他（輸出）` | o_dev_ip_addr 等 6 條 | `o_dev_ip_addr`、`o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port`、`o_pld_len` |

</details>

## 埠

<details><summary>32 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_init` | 輸入 | 1 |
| `i_ptp_clk` | 輸入 | 1 |
| `i_ptp_rst` | 輸入 | 1 |
| `i_pps` | 輸入 | 1 |
| `i_ptp` | 輸入 | `[79:0]` |
| `i_pkt_inc` | 輸入 | `[NUM_HOST-1:0]` |
| `i_enum_data` | 輸入 | `[ENUM_DWIDTH-1:0]` |
| `i_hsb_stat` | 輸入 | `[7:0]` |
| `i_backward_compat_rev` | 輸入 | `[15:0]` |
| `o_host_mac_addr` | 輸出 | `[47:0]` |
| `o_host_ip_addr` | 輸出 | `[31:0]` |
| `o_host_udp_port` | 輸出 | `[15:0]` |
| `i_dev_mac_addr` | 輸入 | `[47:0]` |
| `i_eeprom_ip_addr` | 輸入 | `[31:0]` |
| `i_eeprom_ip_addr_vld` | 輸入 | 1 |
| `o_dev_ip_addr` | 輸出 | `[31:0]` |
| `o_dev_udp_port` | 輸出 | `[15:0]` |
| `o_pld_len` | 輸出 | `[15:0]` |
| `i_axis_tvalid` | 輸入 | 1 |
| `i_axis_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_tlast` | 輸入 | 1 |
| `i_axis_tkeep` | 輸入 | `[KEEP_WIDTH-1:0]` |
| `i_axis_tuser` | 輸入 | `[W_NUM_HOST-1:0]` |
| `o_axis_tready` | 輸出 | 1 |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `o_axis_tuser` | 輸出 | `[16+W_NUM_HOST:0]` |
| `i_axis_tready` | 輸入 | 1 |

</details>

## 被誰使用

- [`rx_ls_parser`](README.md)：`u_bootp`
