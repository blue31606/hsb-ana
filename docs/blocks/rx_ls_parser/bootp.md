# `bootp`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **`bootp`**（`u_bootp`）

## 功能綜觀

BOOTP 用戶端，位於 `rx_ls_parser` 內。開機後週期性送出 BOOTP request 宣告本機（vendor 欄位含板級資訊、版本、狀態與 PTP 時間），收到 reply 時取得 IP 位址並輸出。

原始碼：[`fpga/nv_hsb_ip/bootp/bootp.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv)（482 行）。分類：封包資料路徑。

## 方塊圖

[![bootp block view](bootp.svg)](bootp.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_ctrl_cdc_apb` | [`reg_cdc`](../lib/reg_cdc.md) | 把 PTP 時間與 PPS 從外部時脈搬到本模組時脈，放進 BOOTP 封包的 vendor 欄位。 |
| `bootp_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) | 把 BOOTP request 的固定部分（UDP / BOOTP 欄位，含本機 MAC）從向量轉成 AXIS 拍。 |
| `u_hsb_stat_sync` | [`data_sync`](../lib/data_sync.md) | 把 `i_hsb_stat`（裝置狀態）同步到本模組時脈，放進 vendor 欄位。 |
| `bootp_vend_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) | 把 vendor 欄位（板級資訊、版本、狀態、PTP 時間等）轉成 AXIS 拍，接在 BOOTP 固定部分之後。 |
| `axis_to_ciaddr` | [`axis_to_vec`](../lib/axis_to_vec.md) | 收集收到的 BOOTP reply header，本層邏輯從中取出分配給本機的 IP 位址。 |
| 本層邏輯「本層邏輯」 | — | 開機時主動宣告自己、並取得 IP 位址。 |

### `u_ctrl_cdc_apb`（reg_cdc）

把 PTP 時間與 PPS 從外部時脈搬到本模組時脈，放進 BOOTP 封包的 vendor 欄位。

- 輸入來自：本模組的輸入埠（i_pps、i_ptp）
- 輸出送往：`bootp_vend_to_axis`（bootp_vend_data）；本層邏輯「本層邏輯」（ptp_sync_vld）
- 參數：`NBITS = 80`、`REG_RST_VALUE = '0`
- 原始碼：[L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L147-L150)

### `bootp_to_axis`（vec_to_axis）

把 BOOTP request 的固定部分（UDP / BOOTP 欄位，含本機 MAC）從向量轉成 AXIS 拍。

- 輸入來自：本層邏輯「本層邏輯」（axis_data_*、＋trigger）
- 輸出送往：本層邏輯「本層邏輯」（axis_*、axis_is_busy_*）；埠 `o_axis_*`（o_axis_*）；`bootp_vend_to_axis`（axis_*）
- 參數：`DATA_WIDTH = 272`、`PADDED_WIDTH = (300-64)*8`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L317](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L317-L321)

### `u_hsb_stat_sync`（data_sync）

把 `i_hsb_stat`（裝置狀態）同步到本模組時脈，放進 vendor 欄位。

- 輸入來自：本模組的輸入埠（i_hsb_stat）
- 輸出送往：`bootp_vend_to_axis`（bootp_vend_data）
- 參數：`DATA_WIDTH = 8`、`RST_SYNC = "TRUE"`
- 原始碼：[L363](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L363-L366)

### `bootp_vend_to_axis`（vec_to_axis）

把 vendor 欄位（板級資訊、版本、狀態、PTP 時間等）轉成 AXIS 拍，接在 BOOTP 固定部分之後。

- 輸入來自：`bootp_to_axis`（axis_*）；`u_hsb_stat_sync`（bootp_vend_data）；本模組的輸入埠（bootp_vend_data）；`u_ctrl_cdc_apb`（bootp_vend_data）
- 輸出送往：本層邏輯「本層邏輯」（axis_vend_*、axis_vend_is_busy_*）；埠 `o_axis_*`（o_axis_*）
- 參數：`DATA_WIDTH = BOOTP_VEND_DATA_WIDTH`、`PADDED_WIDTH = 64*8`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L377](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L377-L381)

### `axis_to_ciaddr`（axis_to_vec）

收集收到的 BOOTP reply header，本層邏輯從中取出分配給本機的 IP 位址。

- 輸入來自：埠 `i_axis_*`（i_axis_*）
- 輸出送往：本層邏輯「本層邏輯」（bootp_hdr、bootp_hdr_valid）
- 參數：`DATA_WIDTH = 496`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L424](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L424-L427)

### 本層邏輯「本層邏輯」

開機時主動宣告自己、並取得 IP 位址。狀態機：`i_init` 後進 BOOTP_REQ，觸發 `bootp_to_axis`（以及帶廠商資訊的 `bootp_vend_to_axis`）送出一個 BOOTP request，依序對每個 host 埠各送一次（`out_host_idx` 輪流）；BOOTP_WAIT 等送完；所有埠都送過後在 BOOTP_RPT 等待，直到 PTP 同步事件（`ptp_sync_vld`，約每秒一次）才再送一輪，同時 `psn` 加一——所以 BOOTP request 也充當週期性的廣播宣告。request 內容（`axis_data`）包含裝置 MAC、目前 IP、每個埠的封包計數 `pkt_cnt` 等。IP 位址 `ciaddr` 的來源：收到 BOOTP reply（opcode 2）時採用 reply 中的 ciaddr；或 EEPROM 讀到有效 IP 時（上升沿），各埠取 EEPROM IP 加上埠號。輸出的 host MAC / IP 固定為全 1（廣播），UDP port 固定 12267 / 12268，payload 長度固定 0x12C。

- 輸入來自：`bootp_to_axis`（axis_*、axis_is_busy_*）；`bootp_vend_to_axis`（axis_vend_*、axis_vend_is_busy_*）；`axis_to_ciaddr`（bootp_hdr、bootp_hdr_valid）；埠 `i_axis_*`（i_axis_*）；本模組的輸入埠（i_dev_mac_addr 等 5 條）；`u_ctrl_cdc_apb`（ptp_sync_vld）
- 輸出送往：`bootp_to_axis`（axis_data_*、＋trigger）；埠 `o_axis_*`（o_axis_*）；本模組的輸出埠（o_dev_ip_addr 等 6 條）
- 詳細說明：[本層邏輯](bootp-logic.md)

## 運作細節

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

`rx_parser` 把 dest MAC = 本機、UDP dest 埠 = 12268 的封包歸為 BOOTP（不檢查 dest IP）。`bootp` 的輸入 `tready` 固定為 1；收到 op = 2（BOOTP reply）時，**不檢查 xid 或 chaddr**，直接取 byte 58–61（BOOTP `yiaddr`）當作收到它的 host 埠的 IP（[L454–L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L454-L460)）。

IP 來源：reset 時是預設 `192.168.0.2 + k`；之後**最後發生的事件勝出**：BOOTP reply 更新收到 reply 的那個 host 埠，EEPROM `ip_addr_vld` 上升緣更新所有埠（host 埠 k 用 EEPROM IP + k）。兩者在同一拍發生時 BOOTP reply 優先（[bootp.sv#L454–L466](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L454-L466)）。

## 參考

<details markdown="1"><summary>參數（5）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `IP_DEFAULT` | `0` |  |
| `AXI_DWIDTH` | `64` |  |
| `ENUM_DWIDTH` | `296` |  |
| `NUM_HOST` | `1` |  |
| `UUID` | `128'h0000_0000_0000_0000_0060_0DCA_FEC0_FFEE` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_ls_parser`](README.md) | [`u_bootp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L269) | `IP_DEFAULT = 32'hC0A80002`、`AXI_DWIDTH = AXI_LS_DWIDTH`、`ENUM_DWIDTH = ENUM_DWIDTH`、`NUM_HOST = NUM_HOST`、`UUID = UUID` |

</details>

<details markdown="1"><summary>連線明細（18）</summary>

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

<details markdown="1"><summary>埠（32）</summary>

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

被誰使用：[`rx_ls_parser`](README.md)（`u_bootp`）
