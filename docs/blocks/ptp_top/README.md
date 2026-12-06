# `ptp_top`

位置：[`HOLOLINK_top`](../README.md) › **`ptp_top`**（`u_ptp_top`）

## 功能綜觀

IEEE 1588 / gPTP 的 slave 時鐘，整個 IP 一份。

從 host 收 PTP 訊息（Sync、Follow_Up、Delay_Resp、Pdelay 類），量測與 master 的時間差與路徑延遲，再以數位 PLL 調整本地計時器的頻率；首次同步時直接載入 master 時間。輸出秒、奈秒與 PPS，供時間戳與其他模組使用。Delay_Req / Pdelay_Req 經 `eth_pkt` 送出。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv)（516 行）。分類：時間・同步・reset。

## 方塊圖

[![ptp_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | PTP 的 APB 暫存器：設定 profile（1588 / gPTP、E2E / P2P）、domain、DPLL 參數、平均係數 |
| `u_tx_vld_pulse_sync` | [`pulse_sync`](../lib/pulse_sync.md) | 把外部送出時間戳有效脈衝 `i_ptp_tx_ts_vld` 同步到 PTP 時脈，送給 `u_ptp_dly`。 |
| `u_ptp_ingress` | [`ptp_ingress`](ptp_ingress.md) | 從 host 收到的 PTP 封包中取出 PTP 訊息部分（去掉前面的 header），並記錄接收時間。 |
| `u_ptp_parser` | [`ptp_parser`](ptp_parser.md) | 解析 PTP 訊息：依 messageType 分出 Sync、Follow_Up、Delay_Resp、Pdelay 類訊息… |
| `u_ptp_timer` | [`ptp_timer`](ptp_timer.md) | 本地 PTP 時鐘（秒 + 奈秒 + 小數奈秒）。 |
| `u_ptp_sync` | [`ptp_sync`](ptp_sync.md) | 處理 Sync / Follow_Up… |
| `u_ptp_dly` | [`ptp_dly`](ptp_dly.md) | 延遲量測：產生 Delay_Req（E2E）或 Pdelay_Req（P2P）訊息… |
| `u_ptp_calc` | [`ptp_calc`](ptp_calc.md) | 由四個時間戳計算 mean path delay 與 offset from master（`ofm`），含移動平均，輸出給 DPLL。 |
| `u_dpll` | [`dpll`](dpll.md) | 數位鎖相迴路：以 offset 為誤差，計算本地時鐘的頻率 / 相位調整值 `fa_adj` 送給 `u_ptp_timer`。 |
| `u_ptp_egress` | [`ptp_egress`](ptp_egress.md) | 把要送出的 PTP 訊息組成完整封包（加上 Ethernet / IP / UDP header）… |
| 本層邏輯「本層邏輯」 | — | PTP 鎖定流程的控制旗標。 |

### `u_reg_map`（s_apb_reg）

PTP 的 APB 暫存器：設定 profile（1588 / gPTP、E2E / P2P）、domain、DPLL 參數、平均係數；狀態字收集各子區塊的量測值（offset、mean delay、計時器）。

- 輸入來自：`u_ptp_dly`（stat_reg）；`u_dpll`（stat_reg）；埠 `APB`（APB）；`u_ptp_timer`（stat_reg）；`u_ptp_calc`（stat_reg）；`u_ptp_sync`（stat_reg）
- 輸出送往：`u_ptp_calc`（avg_fact 等 4 條）；`u_dpll`（dpll_cfg1 等 5 條）；`u_ptp_dly`（is_1588_e2e 等 4 條）；`u_ptp_parser`（is_gPTP、ptp_domain）
- 參數：`N_CTRL = ptp_nctrl`、`N_STAT = ptp_nstat`、`W_OFST = w_ofst`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L196-L202)

### `u_tx_vld_pulse_sync`（pulse_sync）

把外部送出時間戳有效脈衝 `i_ptp_tx_ts_vld` 同步到 PTP 時脈，送給 `u_ptp_dly`。

- 輸入來自：本模組的輸入埠（i_ptp_tx_ts_vld）
- 輸出送往：`u_ptp_dly`（tx_ts_vld_sync）
- 原始碼：[L277](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L277)

### `u_ptp_ingress`（ptp_ingress）

從 host 收到的 PTP 封包中取出 PTP 訊息部分（去掉前面的 header），並記錄接收時間。

- 輸入來自：埠 `i_axis_*`（i_axis_*）
- 輸出送往：`u_ptp_parser`（ptp_rx_axis_*、＋ptp_rx_data、ptp_rx_vld）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L291](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L291-L297)

### `u_ptp_parser`（ptp_parser）

解析 PTP 訊息：依 messageType 分出 Sync、Follow_Up、Delay_Resp、Pdelay 類訊息，取出時間戳、correctionField、source port 等欄位，檢查 domain 與 profile。

- 輸入來自：`u_reg_map`（is_gPTP、ptp_domain）；`u_ptp_ingress`（ptp_rx_axis_*、＋ptp_rx_data、ptp_rx_vld）
- 輸出送往：`u_ptp_sync`（src_por_*、＋cf_ns 等 7 條）；`u_ptp_dly`（req_src_por_*、src_por_*、＋cf_ns 等 10 條）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L316](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L316-L318)

### `u_ptp_timer`（ptp_timer）

本地 PTP 時鐘（秒 + 奈秒 + 小數奈秒）。每拍依頻率調整值 `fa_adj` 前進；收到 Sync 時可直接載入主時鐘時間（`sync_ld`）。

- 輸入來自：`u_dpll`（fa_adj、fa_adj_vld）；本模組的輸入埠（i_enable）；`u_ptp_sync`（sync_ld、sync_t1_ts）；本層邏輯「本層邏輯」（latch_sync）
- 輸出送往：`u_reg_map`（stat_reg）；`u_ptp_calc`（ip_dly_asymm）；`u_ptp_sync`（nano_sec、sec）；`u_ptp_dly`（nano_sec 等 3 條）；本模組的輸出埠（o_frac_nano_sec 等 4 條）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L345](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L345-L351)

### `u_ptp_sync`（ptp_sync）

處理 Sync / Follow_Up：記錄 t1（主時鐘送出時間）與 t2（本地接收時間），首次同步時載入時鐘，並觸發送出 Delay_Req。

- 輸入來自：`u_ptp_parser`（src_por_*、＋cf_ns 等 7 條）；`u_ptp_timer`（nano_sec、sec）
- 輸出送往：`u_ptp_dly`（dly_req）；`u_ptp_calc`（follow_up_cf_ns 等 5 條）；`u_reg_map`（stat_reg）；`u_ptp_timer`（sync_ld、sync_t1_ts）
- 原始碼：[L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L370)

### `u_ptp_dly`（ptp_dly）

延遲量測：產生 Delay_Req（E2E）或 Pdelay_Req（P2P）訊息，記錄 t3 / t4（或 Pdelay 的四個時間戳），交給 `u_ptp_calc`。

- 輸入來自：`u_ptp_parser`（req_src_por_*、src_por_*、＋cf_ns 等 10 條）；`u_reg_map`（is_1588_e2e 等 4 條）；`u_ptp_sync`（dly_req）；本模組的輸入埠（i_dev_mac_addr）；`u_ptp_timer`（nano_sec 等 3 條）；`u_tx_vld_pulse_sync`（tx_ts_vld_sync）
- 輸出送往：`u_ptp_calc`（dly_cf_ns 等 7 條）；`u_reg_map`（stat_reg）；`u_ptp_egress`（ptp_tx_data 等 3 條）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L394](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L394-L397)

### `u_ptp_calc`（ptp_calc）

由四個時間戳計算 mean path delay 與 offset from master（`ofm`），含移動平均，輸出給 DPLL。

- 輸入來自：`u_reg_map`（avg_fact 等 4 條）；`u_ptp_dly`（dly_cf_ns 等 7 條）；`u_ptp_sync`（follow_up_cf_ns 等 5 條）；`u_ptp_timer`（ip_dly_asymm）；本層邏輯「本層邏輯」（first_dly_rx_dpll_en、first_sync_rx_dpll_en）
- 輸出送往：`u_reg_map`（stat_reg）；本層邏輯「本層邏輯」（mean_dly_vld）；`u_dpll`（ofm、ofm_vld）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L439](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L439-L442)

### `u_dpll`（dpll）

數位鎖相迴路：以 offset 為誤差，計算本地時鐘的頻率 / 相位調整值 `fa_adj` 送給 `u_ptp_timer`。

- 輸入來自：`u_reg_map`（dpll_cfg1 等 5 條）；`u_ptp_calc`（ofm、ofm_vld）
- 輸出送往：`u_ptp_timer`（fa_adj、fa_adj_vld）；`u_reg_map`（stat_reg）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L470](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L470-L472)

### `u_ptp_egress`（ptp_egress）

把要送出的 PTP 訊息組成完整封包（加上 Ethernet / IP / UDP header），從 `o_axis_*` 送往 `eth_pkt`。

- 輸入來自：`u_ptp_dly`（ptp_tx_data 等 3 條）
- 輸出送往：埠 `o_axis_*`（o_axis_*）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L489](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L489-L495)

### 本層邏輯「本層邏輯」

PTP 鎖定流程的控制旗標。`pps_det` 是一個 3 位移位暫存器：每個 PPS 移入 1，收到 Sync（`sync_ld`）就清 0——連續 3 個 PPS 都沒收到 Sync（`pps_det[2]`）視為失鎖。`latch_sync` / `latch_dly` 在 DPLL 致能的上升沿或失鎖時拉起，表示「下一個 Sync / Delay 結果要拿來重新粗同步」；用掉後清 0。`first_sync_rx` / `first_dly_rx` 記錄是否收到過 Sync / Delay 結果，`*_dpll_en` 版本表示 DPLL 致能後是否已完成第一次，失鎖或關閉 DPLL 時清除。`first_sync_rx_dpll_en` 輸出成 `o_ptp_en_sync_rx`，這四個旗標也放在狀態暫存器 `ptp_sync_stat` 供軟體查詢。

- 輸入來自：`u_ptp_calc`（mean_dly_vld）
- 輸出送往：`u_ptp_calc`（first_dly_rx_dpll_en、first_sync_rx_dpll_en）；`u_ptp_timer`（latch_sync）；本模組的輸出埠（o_ptp_en_sync_rx）
- 詳細說明：[本層邏輯](ptp_top-logic.md)

## 運作細節

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`ptp_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv) | 515 | 頂層、暫存器、首次同步控制 |
| [`ptp_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_pkg.sv) | 60 | 常數 |
| [`ptp_ingress.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv) | 227 | 去 L2 header、HIF → PTP 跨時脈、攤平 |
| [`ptp_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_parser.sv) | 125 | 解析 PTP header 與 body |
| [`ptp_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv) | 131 | Sync / Follow_Up 配對，取 t1、t2 |
| [`ptp_dly.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv) | 439 | Delay_Req / Pdelay 收送與時間戳 |
| [`ptp_calc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv) | 357 | offset 與 mean delay 計算 |
| [`dpll.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv) | 112 | PI 迴路濾波器 |
| [`ptp_timer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv) | 207 | 本地計時器、PPS、內部延遲補償 |
| [`ptp_egress.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv) | 113 | TX 封包輸出 |

實例：[`HOLOLINK_top.sv#L689`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L689)（`EXT_PTP` 未定義時）。### 參數

| 參數 | 傳入 | 說明 |
|---|---|---|
| `HIF_CLK_FREQ` | `HIF_CLK_FREQ` | 用來算 HIF 端的內部延遲 |
| `PTP_CLK_FREQ` | `PTP_CLK_FREQ` | 計時器時脈；決定每拍的奈秒增量 |
| `AXI_DWIDTH` | `HOST_WIDTH` | |
| `NUM_HOST` | `HOST_IF_INST` | 只有 host 0 接到 PTP，其他埠綁 0 |
| `W_USER` | 17 | 收到封包的 VLAN 資訊 |

`ptp_pkg` 常數：`W_DLY = W_OFM = W_FA = 24`（offset、delay、頻率調整都是 24-bit 有號數），`W_FRAC_NS = 24`（奈秒的小數位數）。

### 介面

| 方向 | 名稱 | 時脈 | 說明 |
|---|---|---|---|
| in | `i_axis_*` | HIF | `rx_parser[0].o_ptp_axis_*`（EtherType 0x88F7、PTP multicast MAC、已去 VLAN） |
| out | `o_axis_*` | HIF | → `eth_pkt[0]` 第 1 埠 |
| in | `i_ptp_tx_ts_vld` | HIF | `eth_pkt[0].o_ptp_val`：PTP 封包離開 `eth_pkt` 仲裁器 |
| in | `i_enable` | | `init_done`。在 `ptp_timer` 內沒有被使用 |
| out | `o_sec[47:0]`、`o_nano_sec[31:0]`、`o_frac_nano_sec[47:0]` | PTP | 本地時間 |
| out | `o_pps` | PTP | 奈秒進位到秒時的一拍脈衝 |
| out | `o_ptp_en_sync_rx` | PTP | 已在 DPLL 啟用後收到 Sync → `bootp` 的 `hsb_stat[0]` |

### 行為

#### 接收（`ptp_ingress`、`ptp_parser`）

1. `axis_drop` 去掉 14 byte Ethernet header（VLAN 已由 `rx_parser` 移除）。
2. 雙時脈 `axis_buffer` 跨到 PTP 時脈，深度依時脈比與寬度決定（16 / 8 / 32 / 64 / 128）。
3. `axis_to_vec` 攤平前 76 byte（`PTP_INGRESS_WIDTH`；RTL 註解寫「68 byte 的 Delay_Resp」，但 Delay_Resp message 只有 54 byte，L2 header 在 `axis_to_vec` 之前已經由 `axis_drop` 去掉，所以 76 byte 有餘裕）。
4. `ptp_parser` 是純組合邏輯，固定 offset 解析：messageType（byte 0）、majorSdoId、versionPTP、domain、flags、correctionField、sourcePortIdentity、sequenceId、timestamp（byte 34–43）、requestingPortIdentity（byte 44–53）。
5. 訊息有效條件（[`ptp_parser.sv#L95–L106`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_parser.sv#L95-L106)）：

   | 條件 | 說明 |
   |---|---|
   | `versionPTP == 2` | |
   | majorSdoId | gPTP 時必須 = 1；其他 profile = 0 |
   | `domainNumber == ptp_ctrl_domain` | |
   | `!tuser[16]` | **帶 VLAN 的 PTP 訊息一律丟棄** |

6. 只辨識 Sync（0）、Pdelay_Req（2）、Pdelay_Resp（3）、Follow_Up（8）、Delay_Resp（9）、Pdelay_Resp_Follow_Up（A）。**Announce、Signaling、Management 都被忽略，沒有 BMCA**：HSB 會跟隨 domain 內任何送 Sync 的 master。
7. correctionField 只取 byte 8–13（64-bit 欄位的高 48 bit = 整數奈秒，捨去 16 bit 小數），`twoStepFlag` = flags bit 9（[ptp_parser.sv#L71–L81](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_parser.sv#L71-L81)）。

#### 接收時間戳

**RX 時間戳不是在 MAC 取的。** `ptp_sync` 與 `ptp_dly` 在 `ptp_parser` 判定訊息有效的那一拍，直接取樣 `ptp_timer` 的 `{sec, nano_sec}`（[`ptp_sync.sv#L80`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L80)）。這一拍已經經過 `rx_parser` 的 store-and-forward、IPv4 檢查、`axis_drop`、跨時脈 FIFO 與 `axis_to_vec`。

這段內部延遲由 `ptp_timer` 以參數估算（[`ptp_timer.sv#L101–L135`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L101-L135)），輸出 `o_dly_asymm_ns`（狀態暫存器 `ptp_ip_dly_asymm`），在 `ptp_calc` 裡加回 offset：

```systemverilog
NUM_CLK_DLY_ASYMM_HIF = (64/AXIS_BYTE) + mod + 8 + (14/AXIS_BYTE) + mod + 2   // PTP 較慢時
NUM_CLK_DLY_ASYMM_PTP = 2 + (50/AXIS_BYTE) + mod + 1 + 1                      // PTP 較慢時
NUM_CLK_DLY_ASYMM_PTP = 6 + 1                                                 // 其他情況
NUM_CLK_DLY_ASYMM_HIF = (64/AXIS_BYTE) + mod + 8 + (64/AXIS_BYTE) + mod       // 其他情況
dly_asymm_tot = NUM_CLK_DLY_ASYMM_PTP × ptp_inc + NUM_CLK_DLY_ASYMM_HIF × hif_inc
```

它是固定的拍數估計，不包含 MAC 內部延遲與 FIFO 佔用量變化。剩下的誤差用 `ptp_ctrl_dly`（軟體設定的不對稱補償，預設 `0x38` = 56 ns）修正。

#### 傳送時間戳

TX 時間戳取在 PTP 封包的 `tlast` 被 `eth_pkt` 仲裁器接受時（`eth_pkt.o_ptp_val`），經 `pulse_sync` 跨到 PTP 時脈後取樣計時器（[`ptp_dly.sv#L349–L365`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L349-L365)）。這和 MAC 實際送出 SFD 的時間也有固定差距。

#### Sync 處理（`ptp_sync`）

狀態機 `IDLE ⇄ SYNC`：

| 事件 | 動作 |
|---|---|
| Sync（one-step，`flags[9] = 0`） | t1 = 訊息內 timestamp，t2 = 本地時間，`sync_ld`、`dly_req` 脈衝 |
| Sync（two-step） | 記下 t2、cf、sequenceId、sourcePortIdentity，進 `SYNC` |
| `SYNC` 中收到相符的 Follow_Up | t1 = Follow_Up 的 preciseOriginTimestamp，加上 Follow_Up 的 cf，`sync_ld`、`dly_req` |
| `SYNC` 中又收到 Sync | 以新的 Sync 取代 |
| `SYNC` 中收到不相符的 Follow_Up | 忽略，繼續等 |

Follow_Up 相符的條件是 sequenceId、sourcePortIdentity 的 clockIdentity 與 portNumber 都與 Sync 相同（[ptp_sync.sv#L110–L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L110-L117)）。`dly_req` 只在 E2E 模式觸發 Delay_Req（每個 Sync 一次）。

#### 延遲量測（`ptp_dly`）

**E2E（profile 0）**：每個 Sync 後送一個 Delay_Req（dest `01:1B:19:00:00:00`，44 byte message、60 byte 封包）。TX 時間戳為 t1'；收到 Delay_Resp 且 sequenceId 與 requestingPortIdentity（本機 clockIdentity、portNumber）都相符時（`is_src_resp_match`，[ptp_dly.sv#L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L225)），receiveTimestamp 為 t2'，`dly_ld`。sequenceId 從 0 開始，每次送出 Delay_Req / Pdelay_Req 加 1（[ptp_dly.sv#L244–L260](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L244-L260)）。

下圖是兩種模式的訊息交換與 HSB 取時間戳的位置（★ = HSB 取樣本地計時器）：

```mermaid
sequenceDiagram
  participant M as Master / 對端
  participant H as HSB（slave）
  Note over M,H: E2E（profile 0），two-step Sync
  M->>H: Sync（t1 在 Follow_Up 中）
  Note right of H: ★ t2 = ptp_parser 判定有效時
  M->>H: Follow_Up（preciseOriginTimestamp = t1）
  Note right of H: sync_ld → ptp_calc（offset）、dly_req
  H->>M: Delay_Req
  Note right of H: ★ t1′ = eth_pkt 接受 tlast 時
  M->>H: Delay_Resp（receiveTimestamp = t2′）
  Note right of H: sequenceId 相符 → dly_ld（mean delay）
  Note over M,H: P2P / gPTP（profile 2 / 1），每個 PPS 一次
  H->>M: Pdelay_Req
  Note right of H: ★ t1′
  M->>H: Pdelay_Resp（requestReceiptTimestamp = t2）
  Note right of H: ★ t4
  M->>H: Pdelay_Resp_Follow_Up（responseOriginTimestamp = t3）
  Note right of H: dly_ld
```

**P2P / gPTP（profile 2 / 1）**：

- 每個 PPS 送一個 Pdelay_Req（dest `01:80:C2:00:00:0E`，54 byte message、68 byte 封包）。
- 收 Pdelay_Resp（記 t2 = requestReceiptTimestamp、t4 = 本地時間）與 Pdelay_Resp_Follow_Up（t3 = responseOriginTimestamp），比對 sequenceId 與 requestingPortIdentity。
- **也會回應**對方的 Pdelay_Req：送 two-step Pdelay_Resp，TX 後再送 Pdelay_Resp_Follow_Up 帶實際送出時間。
- 收到 Pdelay_Resp 時，只有 two-step 的才記錄 t4 並等 Follow_Up；**one-step 的 Pdelay_Resp 直接 `dly_ld`，但 t3、t4 沒有更新**（[ptp_dly.sv#L398–L410](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L398-L410)），計算會用到舊值。也就是 P2P / gPTP 只支援 two-step 的對端。
- 送出新的請求時，接收狀態機回到等 Pdelay_Resp，舊的回應不再接受。

本機 clockIdentity = `{MAC[47:24], 0xFFFE, MAC[23:0]}`，portNumber = 1。TX 封包所有欄位在 PTP 時脈組好，經 `reg_cdc` 到 HIF 時脈，由 `ptp_egress` 的 `vec_to_axis_dyn_len` 依長度送出。PTP TX 封包的 `tuser = 0`，**不帶 VLAN**。

#### 計算（`ptp_calc`）

兩個獨立的狀態機（[ptp_calc.sv#L181–L336](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L181-L336)）：Sync 路徑 `IDLE → TS1 → TS2 → SUB → CF_ADD → CORR → ADD_DLY`，Delay 路徑 `IDLE → TS1 → TS2 → SUB_SM → CF_SM →（P2P：TS3 → TS4 → SUB_MS）→ ADD_SM_MS → ABS → MEAN`。每個時間戳先轉成單一奈秒數 `sec[31:0] × 10^9 + ns[29:0]`（共用一組 DSP 乘法，輸入、乘法、輸出各一級暫存器，每個時間戳佔 5 拍（`sync_timer` 從 0 數到 4 才離開）），再取低 `W_OFM = 24` bit 做差。correctionField 以 `{1'b0, cf[23:0]}` 加入，結果存回 24 bit，所以整個運算是 mod 2²⁴。負的 correctionField 的低 24 bit 就是它的二補數，截斷後的結果仍然正確；只有結果超出 ±2²³ ns（約 ±8.4 ms）時才會回捲。

`ptp_calc` 只在首次同步之後才啟動：`i_sync_ld = sync_ld && first_sync_rx_dpll_en`、`i_dly_ld = dly_ld && first_dly_rx_dpll_en`（[`ptp_top.sv#L453`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L453)、[`#L462`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L462)）。

```
offset (ofm)  = (t1 − t2) + cf_sync + (dly_asymm_cfg + dly_asymm_ip) + mean_delay_avg
mean_delay    = | (t1' − t2') + cf_dly + (t3 − t4) | / 2        // P2P
mean_delay    = | (t1' − t2') + cf_dly + (t1 − t2 + cf_sync) | / 2   // E2E
```

正負號：`ofm ≈ master 時間 − 本地時間`。`ofm > 0` 表示本地落後，DPLL 會加快計時器。E2E 的 `dly_ms` 是 Delay 狀態機在 `IDLE` 時持續追蹤的最新 `ofm_no_dly`，也就是「最近一次 Sync」的 t1 − t2 + cf，與這次 Delay_Req 之間沒有配對。`dly` 取絕對值後再除以 2，負的結果會被翻正而不是報錯。

`mean_delay` 經 `moving_avg`（視窗 2^`avg_fact` 筆，最多 8）平滑。RX 方向的內部延遲 `dly_asymm` 只加在 offset 上；不對稱補償 `ptp_ctrl_dly` 由軟體設定。

#### 首次同步與 DPLL

`ptp_top` 的首次同步邏輯（[`ptp_top.sv#L226–L273`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L226-L273)）：

1. DPLL 啟用（`ptp_ctrl[1:0] != 0`）的上升緣，或連續 3 個 PPS 沒收到 Sync，設定 `latch_sync`。
2. 下一個 Sync 載入時，`ptp_timer` 直接把時間**設成 t1**（不含延遲修正），`latch_sync` 清除。
3. 之後的 Sync 才進 `ptp_calc` 算 offset，交給 DPLL 微調。

`dpll`（PI 濾波器，[`dpll.sv#L63–L107`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L63-L107)）：

```
fa = (ofm >>> g1) + Σ (ofm >>> g2)       // g1 = dpll_cfg1[2:0]、g2 = dpll_cfg2[2:0]
```

增益是算術右移；`ptp_ctrl[0]` / `[1]` 分別開關比例項與積分項。積分項關閉時累加器清 0；累加器沒有飽和處理。`fa` 每次 `ofm_vld`（每個 Sync）更新一次，延遲 3 拍（[dpll.sv#L63–L107](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L63-L107)）。

**迴路增益估算**：

| 量 | 值 |
|---|---|
| `fa` 的 1 個單位 | 每拍 2^-24 ns ≈ 0.0596 fs / 9.9555 ns ≈ **6 ppb** |
| `fa` 範圍（24-bit 有號） | ±2^23 單位 ≈ ±5 % |
| `ofm = 1 µs`、`g1 = 2` 的比例項 | 250 單位 ≈ 1.5 ppm，也就是每秒修正約 1.5 µs |
| 積分項（`g2 = 2`） | 每個 Sync 再累加 250 單位 |

所以預設設定下，µs 級的偏移在數秒內收斂；偏移很大時依賴首次同步（直接設定時間）而不是 DPLL。

#### 計時器（`ptp_timer`）

- `inc` = 每個 PTP 時脈的奈秒增量，24 bit 小數。預設 `10^9 × 2^24 / PTP_CLK_FREQ`，收到 `fa_adj` 時改成 `default_inc + fa_adj`。**DPLL 只調頻率，不跳時間**（除了首次同步）。
- 奈秒累加到 10^9 時進位秒並產生 `pps`。用「下下拍」的值（`nano_sec_2inc`）提前一拍比較，比較再拆成高低兩段（`W_GT_BIL_COMP`）。
- 秒在內部是 **32 bit**（`logic [31:0] sec`），`o_sec = {16'd0, sec}`；首次同步載入 `i_sync_ts[79:32]` 時高 16 bit 被截掉（[ptp_timer.sv#L67–L70](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L67-L70)、[ptp_timer.sv#L174–L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L174-L201)）。奈秒輸出捨去小數（`o_nano_sec`），小數另外輸出（`o_frac_nano_sec`）。
- 「下下拍」的計算技巧：`nano_sec_2inc[W:1] = nano_sec[W:1] + inc`，等於 `nano_sec + 2 × inc`，只用一個加法器（[ptp_timer.sv#L146–L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L146-L148)）。
- 進位比較拆成兩段：`ns[30:10] ≥ 10^9[30:10]` 且 `ns[9:8] ≥ 10^9[9:8]`，忽略低 8 bit（10^9 = `0x3B9A_CA00` 低 8 bit 為 0）。這兩段 AND 不等於完整比較，但奈秒每拍只前進約 10 ns、單調遞增，第一次跨過 10^9 時兩段一定同時成立，結果正確（[ptp_timer.sv#L150–L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L150-L156)）。
- 首次同步載入（`i_sync_ts_vld`）時奈秒小數清 0，那一拍不產生 PPS。

## 暫存器

[暫存器位址與欄位](ptp_top-regs.md)：`u_reg_map`，共 18 個暫存器。

## 參考

<details markdown="1"><summary>參數（8）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `HIF_CLK_FREQ` | `156250000` | clock period in Hz |
| `PTP_CLK_FREQ` | `100000000` | clock period in Hz |
| `AXI_DWIDTH` | `64` |  |
| `W_USER` | `4` |  |
| `NUM_HOST` | `2` |  |
| `W_NUM_HOST` | `NUM_HOST>1 ? $clog2(NUM_HOST) : 1` |  |
| `KEEP_WIDTH` | `AXI_DWIDTH/8` |  |
| `SYNC_CLK` | `0` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_ptp_top`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L697) | `HIF_CLK_FREQ = `HIF_CLK_FREQ`、`PTP_CLK_FREQ = `PTP_CLK_FREQ`、`AXI_DWIDTH = `HOST_WIDTH`、`NUM_HOST = `HOST_IF_INST`、`SYNC_CLK = SYNC_CLK_HIF_PTP`、`W_USER = VLAN_TUSER` |

</details>

<details markdown="1"><summary>連線明細（34）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_ptp_parser` | `u_ptp_sync` | src_por_*<br/>＋cf_ns 等 7 條 | `cf_ns`、`flag`、`follow_up_msg_vld`、`seq_id`、`src_clkid`、`src_portid`、`sync_msg_vld`、`timestamp` |
| `u_ptp_parser` | `u_ptp_dly` | req_src_por_*、src_por_*<br/>＋cf_ns 等 10 條 | `cf_ns`、`dly_resp_msg_vld`、`pdly_req_msg_vld`、`pdly_resp_follow_up_msg_vld`、`pdly_resp_msg_vld`、`req_src_portid`、`req_src_portidentity`、`seq_id` …（共 12） |
| `u_reg_map` | `u_ptp_calc` | avg_fact 等 4 條 | `avg_fact`、`dly_asymm`、`is_1588_p2p`、`is_gPTP` |
| `u_reg_map` | `u_dpll` | dpll_cfg1 等 5 條 | `dpll_cfg1`、`dpll_cfg1_en`、`dpll_cfg2`、`dpll_cfg2_en`、`dpll_en` |
| `u_reg_map` | `u_ptp_dly` | is_1588_e2e 等 4 條 | `is_1588_e2e`、`is_1588_p2p`、`is_gPTP`、`ptp_domain` |
| `u_reg_map` | `u_ptp_parser` | is_gPTP、ptp_domain | `is_gPTP`、`ptp_domain` |
| `u_ptp_dly` | `u_ptp_calc` | dly_cf_ns 等 7 條 | `dly_cf_ns`、`dly_follow_up_cf_ns`、`dly_ld`、`dly_t1_ts`、`dly_t2_ts`、`dly_t3_ts`、`dly_t4_ts` |
| `u_ptp_dly` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_sync` | `u_ptp_dly` | dly_req | `dly_req` |
| `u_dpll` | `u_ptp_timer` | fa_adj、fa_adj_vld | `fa_adj`、`fa_adj_vld` |
| `u_dpll` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_sync` | `u_ptp_calc` | follow_up_cf_ns 等 5 條 | `follow_up_cf_ns`、`sync_cf_ns`、`sync_ld`、`sync_t1_ts`、`sync_t2_ts` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_ptp_ingress` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `其他（輸入）` | `u_ptp_dly` | i_dev_mac_addr | `i_dev_mac_addr` |
| `其他（輸入）` | `u_ptp_timer` | i_enable | `i_enable` |
| `其他（輸入）` | `u_tx_vld_pulse_sync` | i_ptp_tx_ts_vld | `i_ptp_tx_ts_vld` |
| `u_ptp_timer` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_timer` | `u_ptp_calc` | ip_dly_asymm | `ip_dly_asymm` |
| `u_ptp_calc` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_calc` | `本層邏輯` | mean_dly_vld | `mean_dly_vld` |
| `u_ptp_timer` | `u_ptp_sync` | nano_sec、sec | `nano_sec`、`sec` |
| `u_ptp_timer` | `u_ptp_dly` | nano_sec 等 3 條 | `nano_sec`、`pps`、`sec` |
| `u_ptp_timer` | `其他（輸出）` | o_frac_nano_sec 等 4 條 | `o_frac_nano_sec`、`o_nano_sec`、`o_pps`、`o_sec` |
| `u_ptp_egress` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_ptp_calc` | `u_dpll` | ofm、ofm_vld | `ofm`、`ofm_vld` |
| `u_ptp_ingress` | `u_ptp_parser` | ptp_rx_axis_*<br/>＋ptp_rx_data、ptp_rx_vld | `ptp_rx_axis_tuser`、`ptp_rx_data`、`ptp_rx_vld` |
| `u_ptp_dly` | `u_ptp_egress` | ptp_tx_data 等 3 條 | `ptp_tx_data`、`ptp_tx_len`、`ptp_tx_vld` |
| `u_ptp_sync` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_sync` | `u_ptp_timer` | sync_ld、sync_t1_ts | `sync_ld`、`sync_t1_ts` |
| `u_tx_vld_pulse_sync` | `u_ptp_dly` | tx_ts_vld_sync | `tx_ts_vld_sync` |
| `本層邏輯` | `u_ptp_calc` | first_dly_rx_dpll_en、first_sync_rx_dpll_en | `first_dly_rx_dpll_en`、`first_sync_rx_dpll_en` |
| `本層邏輯` | `u_ptp_timer` | latch_sync | `latch_sync` |
| `本層邏輯` | `其他（輸出）` | o_ptp_en_sync_rx | `o_ptp_en_sync_rx` |

</details>

<details markdown="1"><summary>埠（28）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_apb_clk` | 輸入 | 1 |
| `i_apb_rst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_hif_clk` | 輸入 | 1 |
| `i_hif_rst` | 輸入 | 1 |
| `i_axis_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_tkeep` | 輸入 | `[KEEP_WIDTH-1:0]` |
| `i_axis_tvalid` | 輸入 | 1 |
| `i_axis_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_tlast` | 輸入 | 1 |
| `o_axis_tready` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `i_axis_tready` | 輸入 | 1 |
| `i_dev_mac_addr` | 輸入 | `[47:0]` |
| `i_ptp_tx_ts_vld` | 輸入 | 1 |
| `o_ptp_en_sync_rx` | 輸出 | 1 |
| `i_enable` | 輸入 | 1 |
| `o_pps` | 輸出 | 1 |
| `o_sec` | 輸出 | `[47:0]` |
| `o_nano_sec` | 輸出 | `[31:0]` |
| `o_frac_nano_sec` | 輸出 | `[47:0]` |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`u_ptp_top`）
