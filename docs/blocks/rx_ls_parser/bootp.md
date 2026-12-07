# `bootp`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **`bootp`**（`u_bootp`）

## 功能綜觀

BOOTP 用戶端，位於 `rx_ls_parser` 內。開機後週期性送出 BOOTP request 宣告本機（vendor 欄位含板級資訊、版本、狀態與 PTP 時間），收到 reply 時取得 IP 位址並輸出。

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
| 本層邏輯：本層邏輯 | — | 開機時主動宣告自己、並取得 IP 位址。 |

### `u_ctrl_cdc_apb`（reg_cdc）

把 PTP 時間與 PPS 從外部時脈搬到本模組時脈，放進 BOOTP 封包的 vendor 欄位。

### `bootp_to_axis`（vec_to_axis）

把 BOOTP request 的固定部分（UDP / BOOTP 欄位，含本機 MAC）從向量轉成 AXIS 拍。

### `u_hsb_stat_sync`（data_sync）

把 `i_hsb_stat`（裝置狀態）同步到本模組時脈，放進 vendor 欄位。

### `bootp_vend_to_axis`（vec_to_axis）

把 vendor 欄位（板級資訊、版本、狀態、PTP 時間等）轉成 AXIS 拍，接在 BOOTP 固定部分之後。

### `axis_to_ciaddr`（axis_to_vec）

收集收到的 BOOTP reply header，本層邏輯從中取出分配給本機的 IP 位址。

### 本層邏輯：本層邏輯

開機時主動宣告自己、並取得 IP 位址。狀態機：`i_init` 後進 BOOTP_REQ，觸發 `bootp_to_axis`（以及帶廠商資訊的 `bootp_vend_to_axis`）送出一個 BOOTP request，依序對每個 host 埠各送一次（`out_host_idx` 輪流）；BOOTP_WAIT 等送完；所有埠都送過後在 BOOTP_RPT 等待，直到 PTP 同步事件（`ptp_sync_vld`，約每秒一次）才再送一輪，同時 `psn` 加一——所以 BOOTP request 也充當週期性的廣播宣告。request 內容（`axis_data`）包含裝置 MAC、目前 IP、每個埠的封包計數 `pkt_cnt` 等。IP 位址 `ciaddr` 的來源：收到 BOOTP reply（opcode 2）時採用 reply 中的 ciaddr；或 EEPROM 讀到有效 IP 時（上升沿），各埠取 EEPROM IP 加上埠號。輸出的 host MAC / IP 固定為全 1（廣播），UDP port 固定 12267 / 12268，payload 長度固定 0x12C。

## 運作機制

HSB 用 BOOTP 格式向 host 宣告自己。

### 傳送

- 狀態機：`IDLE` 等 `i_init` → `BOOTP_REQ` 觸發一個封包 → `BOOTP_WAIT` 等送完、換下一個 host 埠 → `BOOTP_RPT`。一輪（所有 host 埠各一次）還沒送完時立即送下一個；一輪送完後等下一個 PPS（`ptp_sync_vld` 是 PPS 經 `reg_cdc` 的結果）。PTP 計時器即使沒有同步也會自由執行、產生 PPS，所以 BOOTP 一定每秒重送。
- 每輪結束 `psn` 加 1。
- 目的：廣播 MAC / IP，UDP 12268 → 12267。
- BOOTP 本體 300 byte（`pld = 0x12C`）：op = 1、htype 1、hlen 6、xid = host 埠號、secs = PTP 秒的低 16 bit、**ciaddr = 這個埠目前的 IP**、chaddr = 本機 MAC。vendor 欄位：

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

### 接收

`rx_parser` 把 dest MAC = 本機、UDP dest 埠 = 12268 的封包歸為 BOOTP（不檢查 dest IP）。`bootp` 的輸入 `tready` 固定為 1；收到 op = 2（BOOTP reply）時，**不檢查 xid 或 chaddr**，直接取 byte 58–61（BOOTP `yiaddr`）當作收到它的 host 埠的 IP。

IP 來源：reset 時是預設 `192.168.0.2 + k`；之後**最後發生的事件勝出**：BOOTP reply 更新收到 reply 的那個 host 埠，EEPROM `ip_addr_vld` 上升緣更新所有埠（host 埠 k 用 EEPROM IP + k）。兩者在同一拍發生時 BOOTP reply 優先。

## 相關

被誰使用：[`rx_ls_parser`](README.md)（`u_bootp`）
