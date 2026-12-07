# `ptp_dly`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_dly`**（`u_ptp_dly`）

## 功能綜觀

路徑延遲量測，位於 `ptp_top` 內。產生 Delay_Req（E2E）或 Pdelay_Req（P2P / gPTP，每個 PPS 一次）訊息，記錄送出與收到回應的時間戳，交給 `ptp_calc`。

## 方塊圖

[![ptp_dly block view](ptp_dly.svg)](ptp_dly.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_ptp_egress_data_cdc` | [`reg_cdc`](../lib/reg_cdc.md) | 把要送出的 PTP 訊息欄位（domain、source port、時間戳等）從 PTP 時脈搬到送出端時脈。 |
| 本層邏輯：本層邏輯 | — | 負責送出量測路徑延遲用的 PTP 訊息，並收集時間戳。 |

### `u_ptp_egress_data_cdc`（reg_cdc）

把要送出的 PTP 訊息欄位（domain、source port、時間戳等）從 PTP 時脈搬到送出端時脈。

### 本層邏輯：本層邏輯

負責送出量測路徑延遲用的 PTP 訊息，並收集時間戳。觸發：gPTP / 1588 P2P 模式下每個 PPS 送一次 Pdelay_Req（`pdly_req_tx`），E2E 模式則由 `ptp_sync` 的 `i_dly_req`（收到 Sync 之後）觸發 Delay_Req。收到對方的 Pdelay_Req 時記下它的收到時間、序號與來源 port（`pdly_req_rx`），準備回 Pdelay_Resp。狀態機 WAIT_FOR_PDLY_REQ_EN 依情況設定要送的訊息（型別、長度 44 / 54 byte、目的 MAC：P2P 用不轉發的多播位址）→ TX_PDLY_REQ 送出 → WAIT_FOR_TX_PDLY_REQ_STAMP 等 MAC 回報送出時間戳：送 Pdelay_Resp 之後，用這個時間戳再送一個 Pdelay_Resp_Follow_Up（two-step）；送 Pdelay_Req / Delay_Req 時則記下 t1。訊息欄位跨到 host 時脈（`u_ptp_egress_data_cdc`）後組成 `ptp_tx_data`（L2 header + PTP 共用 header + 時間戳 + requestingPortIdentity，clockIdentity 由 MAC 插入 `FFFE` 產生），以 `o_ptp_tx_vld` 通知送出。回應訊息到達時以 `is_src_resp_match`（序號、port、clock ID 都相符）過濾，再輸出 t1–t4 與 correctionField（`o_dly_*`）給 `ptp_calc`。

## 相關

被誰使用：[`ptp_top`](README.md)（`u_ptp_dly`）
