# `ptp_dly`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_dly`**（`u_ptp_dly`）

## 功能綜觀

路徑延遲量測，位於 `ptp_top` 內。產生 Delay_Req（E2E）或 Pdelay_Req（P2P / gPTP，每個 PPS 一次）訊息，記錄送出與收到回應的時間戳，交給 `ptp_calc`。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_dly.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv)（440 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![ptp_dly block view](ptp_dly.svg)](ptp_dly.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_ptp_egress_data_cdc` | [`reg_cdc`](../lib/reg_cdc.md) | 把要送出的 PTP 訊息欄位（domain、source port、時間戳等）從 PTP 時脈搬到送出端時脈。 |
| 本層邏輯「本層邏輯」 | — | 負責送出量測路徑延遲用的 PTP 訊息，並收集時間戳。 |

### `u_ptp_egress_data_cdc`（reg_cdc）

把要送出的 PTP 訊息欄位（domain、source port、時間戳等）從 PTP 時脈搬到送出端時脈。

- 輸入來自：本模組的輸入埠（i_ptp_domain、majorSdoId）；本層邏輯「本層邏輯」（req_src_por_*、＋controlField 等 10 條）
- 輸出送往：本層邏輯「本層邏輯」（controlField_sync 等 12 條）；本模組的輸出埠（o_ptp_tx_len）
- 參數：`NBITS = 52+80+80+PTP_TX_WIDTH+1+1+48+8`
- 原始碼：[L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L165-L167)

### 本層邏輯「本層邏輯」

負責送出量測路徑延遲用的 PTP 訊息，並收集時間戳。觸發：gPTP / 1588 P2P 模式下每個 PPS 送一次 Pdelay_Req（`pdly_req_tx`），E2E 模式則由 `ptp_sync` 的 `i_dly_req`（收到 Sync 之後）觸發 Delay_Req。收到對方的 Pdelay_Req 時記下它的收到時間、序號與來源 port（`pdly_req_rx`），準備回 Pdelay_Resp。狀態機 WAIT_FOR_PDLY_REQ_EN 依情況設定要送的訊息（型別、長度 44 / 54 byte、目的 MAC：P2P 用不轉發的多播位址）→ TX_PDLY_REQ 送出 → WAIT_FOR_TX_PDLY_REQ_STAMP 等 MAC 回報送出時間戳：送 Pdelay_Resp 之後，用這個時間戳再送一個 Pdelay_Resp_Follow_Up（two-step）；送 Pdelay_Req / Delay_Req 時則記下 t1。訊息欄位跨到 host 時脈（`u_ptp_egress_data_cdc`）後組成 `ptp_tx_data`（L2 header + PTP 共用 header + 時間戳 + requestingPortIdentity，clockIdentity 由 MAC 插入 `FFFE` 產生），以 `o_ptp_tx_vld` 通知送出。回應訊息到達時以 `is_src_resp_match`（序號、port、clock ID 都相符）過濾，再輸出 t1–t4 與 correctionField（`o_dly_*`）給 `ptp_calc`。

- 輸入來自：`u_ptp_egress_data_cdc`（controlField_sync 等 12 條）；本模組的輸入埠（i_req_src_por_*、i_src_por_*、＋i_cf_ns 等 17 條）
- 輸出送往：`u_ptp_egress_data_cdc`（req_src_por_*、＋controlField 等 10 條）；本模組的輸出埠（o_dly_cf_ns 等 9 條）
- 詳細說明：[本層邏輯](ptp_dly-logic.md)

## 參考

<details markdown="1"><summary>參數（3）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `PTP_EGRESS_WIDTH` | `64*8` |  |
| `NUM_HOST` | `2` |  |
| `W_NUM_HOST` | `NUM_HOST>1 ? $clog2(NUM_HOST) : 1` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_top`](README.md) | [`u_ptp_dly`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L397) | `PTP_EGRESS_WIDTH = PTP_EGRESS_WIDTH`、`NUM_HOST = NUM_HOST` |

</details>

<details markdown="1"><summary>連線明細（6）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_ptp_egress_data_cdc` | `本層邏輯` | controlField_sync 等 12 條 | `controlField_sync`、`eth_mac_addr_sync`、`logMessageInterval_sync`、`majorSdoId_sync`、`messageLength_sync`、`msg_type_sync`、`pdly_req_tx_vld_sync`、`ptp_domain_sync` …（共 12） |
| `其他（輸入）` | `本層邏輯` | i_req_src_por_*、i_src_por_*<br/>＋i_cf_ns 等 17 條 | `i_cf_ns`、`i_dev_mac_addr`、`i_dly_req`、`i_dly_resp_msg_vld`、`i_is_1588_p2p`、`i_nano_sec`、`i_pdly_req_msg_vld`、`i_pdly_resp_follow_up_msg_vld` …（共 19） |
| `其他（輸入）` | `u_ptp_egress_data_cdc` | i_ptp_domain、majorSdoId | `i_ptp_domain`、`majorSdoId` |
| `u_ptp_egress_data_cdc` | `其他（輸出）` | o_ptp_tx_len | `o_ptp_tx_len` |
| `本層邏輯` | `u_ptp_egress_data_cdc` | req_src_por_*<br/>＋controlField 等 10 條 | `controlField`、`eth_mac_addr`、`logMessageInterval`、`messageLength`、`msg_type`、`pdly_req_tx_vld`、`ptp_tx_len`、`req_src_portid` …（共 11） |
| `本層邏輯` | `其他（輸出）` | o_dly_cf_ns 等 9 條 | `o_dly_cf_ns`、`o_dly_follow_up_cf_ns`、`o_dly_ld`、`o_dly_t1_ts`、`o_dly_t2_ts`、`o_dly_t3_ts`、`o_dly_t4_ts`、`o_ptp_tx_data` …（共 9） |

</details>

<details markdown="1"><summary>埠（36）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_hif_clk` | 輸入 | 1 |
| `i_hif_rst` | 輸入 | 1 |
| `i_dev_mac_addr` | 輸入 | `[47:0]` |
| `o_ptp_tx_data` | 輸出 | `[PTP_EGRESS_WIDTH-1:0]` |
| `o_ptp_tx_vld` | 輸出 | 1 |
| `o_ptp_tx_len` | 輸出 | `[PTP_TX_WIDTH-1:0]` |
| `i_is_1588_e2e` | 輸入 | 1 |
| `i_is_1588_p2p` | 輸入 | 1 |
| `i_is_gPTP` | 輸入 | 1 |
| `i_dly_resp_msg_vld` | 輸入 | 1 |
| `i_pdly_req_msg_vld` | 輸入 | 1 |
| `i_pdly_resp_msg_vld` | 輸入 | 1 |
| `i_pdly_resp_follow_up_msg_vld` | 輸入 | 1 |
| `i_two_step` | 輸入 | 1 |
| `i_cf_ns` | 輸入 | `[47:0]` |
| `i_timestamp` | 輸入 | `[79:0]` |
| `i_ptp_domain` | 輸入 | `[7:0]` |
| `i_seq_id` | 輸入 | `[15:0]` |
| `i_src_clkid` | 輸入 | `[63:0]` |
| `i_src_portid` | 輸入 | `[15:0]` |
| `i_req_src_portidentity` | 輸入 | `[63:0]` |
| `i_req_src_portid` | 輸入 | `[15:0]` |
| `i_dly_req` | 輸入 | 1 |
| `i_pps` | 輸入 | 1 |
| `i_sec` | 輸入 | `[47:0]` |
| `i_nano_sec` | 輸入 | `[31:0]` |
| `i_tx_ts_vld` | 輸入 | 1 |
| `o_dly_t1_ts` | 輸出 | `[79:0]` |
| `o_dly_t2_ts` | 輸出 | `[79:0]` |
| `o_dly_t3_ts` | 輸出 | `[79:0]` |
| `o_dly_t4_ts` | 輸出 | `[79:0]` |
| `o_dly_cf_ns` | 輸出 | `[47:0]` |
| `o_dly_follow_up_cf_ns` | 輸出 | `[47:0]` |
| `o_dly_ld` | 輸出 | 1 |

</details>

被誰使用：[`ptp_top`](README.md)（`u_ptp_dly`）
