# `roce_ack`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › **`roce_ack`**（`u_roce_ack`）

## 功能綜觀

RoCE RC 接收端的 ACK / NAK 產生器，位於 `rx_parser` 內（`ENABLE_ROCE_ACK = 1` 時存在）。依收到封包的 BTH（QP、PSN、opcode）與 QP RAM 中的期望 PSN 判斷是否正確，產生 ACK 或 NAK 封包並附加 ICRC。

## 方塊圖

[![roce_ack block view](roce_ack.svg)](roce_ack.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `err_fifo` | [`sc_fifo`](../lib/sc_fifo.md) | 每個封包一筆：記錄 PSN / QP 檢查是否錯誤，供 `rx_parser` 決定是否丟棄該封包。 |
| `roce_ack_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) | 把 ACK 封包的內容（header 欄位與 AETH）從向量轉成 AXIS 拍。 |
| `u_host_qp_ram` | [`s_apb_ram`](../lib/s_apb_ram.md) | host QP RAM（APB 可讀寫）：每個 QP 的對方位址、期望 PSN 等，產生 ACK 時讀出。 |
| `u_roce_icrc` | [`roce_icrc`](../lib/roce_icrc.md) | 計算 ACK 封包的 ICRC 並附加在尾端。 |
| `u_axis_out_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | ACK 封包的輸出緩衝，輸出到 `o_axis_*`。 |
| 本層邏輯：本層邏輯 | — | RoCE RC（可靠連線）接收端的 ACK / NAK 產生。 |

### `err_fifo`（sc_fifo）

每個封包一筆：記錄 PSN / QP 檢查是否錯誤，供 `rx_parser` 決定是否丟棄該封包。

### `roce_ack_to_axis`（vec_to_axis）

把 ACK 封包的內容（header 欄位與 AETH）從向量轉成 AXIS 拍。

### `u_host_qp_ram`（s_apb_ram）

host QP RAM（APB 可讀寫）：每個 QP 的對方位址、期望 PSN 等，產生 ACK 時讀出。

### `u_roce_icrc`（roce_icrc）

計算 ACK 封包的 ICRC 並附加在尾端。

### `u_axis_out_buffer`（axis_buffer）

ACK 封包的輸出緩衝，輸出到 `o_axis_*`。

### 本層邏輯：本層邏輯

RoCE RC（可靠連線）接收端的 ACK / NAK 產生。每個封包的 header（Ethernet / IP / UDP / BTH）在 `i_hdr_valid` 時鎖存；`pending_*` 記住這個封包的資訊（是不是 STX 資料、是否為訊息的第一 / 最後封包、屬於哪個 sensor 通道），等封包收完（`i_pkt_done`，並帶有是否出錯）再決定回應。決策（依優先順序）：(1) 該通道尚未初始化——採用這個封包的 PSN 作為起點並 ACK；(2) 錯誤注入（測試用）——回 NAK 或 RNR NAK；(3) 啟用 RNR 且下游 STX 通道未就緒——回 RNR NAK（請對方稍後重送）；(4) PSN 等於期望值——接受，期望 PSN 加一、訊息結束時 MSN 加一，若封包要求 ACK（`ack_req`）就回 ACK；(5) PSN 大於期望值（中間掉包）——丟棄並回 NAK（sequence error，同一段只回一次，`has_nacked`）；(6) PSN 小於期望值（重複）——丟棄、不回應。新的 PSN / MSN 寫回每通道的狀態 RAM（`sts_ram_*`），回應封包由 `roce_ack_to_axis` 產生，丟棄判定（`pkt_err`）寫進 `err_fifo` 給資料路徑丟包。

## 運作機制

時脈：`i_pclk`（HIF）。

見 [roce_ack.md](../rx_parser/roce_ack.md)。

在 `rx_parser` 內部，只在 `SIF_TX_ROCE_RC_ENABLE` 定義時實例化。對 RoCE RC（Reliable Connection）的 STX 封包做 PSN 檢查，回 ACK / NAK / RNR NAK，並讓 `rx_parser` 丟掉失序或重複的封包。這是 STX 路徑唯一的「背壓」機制：用 RNR NAK 讓 host 暫停重送。

### PSN 判斷

`sif_idx = dest_qp[7:1] - 1`選出狀態 RAM 的位置，RAM 存 `{has_inited, has_nacked, msn[23:0], psn_exp[23:0]}`。每個封包依序判斷：

| 優先順序 | 條件 | 動作 | 回應 |
|---|---|---|---|
| 1 | 不是 RC STX | 不更新狀態，錯誤 = 0 | 無 |
| 2 | `!has_inited`（第一個封包） | `psn_exp = psn + 1` | ACK（若封包要求） |
| 3 | 錯誤注入 | 封包標為錯誤 | NAK 或 RNR NAK |
| 4 | `!i_stx_ready[sif_idx] && enable_rnr` | 封包標為錯誤 | **RNR NAK** |
| 5 | `psn == psn_exp` | `psn_exp + 1`，正常 | ACK（若 BTH `A` bit = 1） |
| 6 | `psn > psn_exp` | 封包標為錯誤（失序） | NAK（每個序列只送一次） |
| 7 | 其他（`psn < psn_exp`） | 封包標為錯誤（重複） | 無 |

`o_is_err = is_err & psn_check_enable`：只有 `psn_check_enable` 時，錯誤才會讓 `rx_parser` 丟包。

### 決策時機

header 解析完（`i_hdr_valid`）時讀狀態 RAM、記下 `pending_*`，但**要等整個封包收完（`i_pkt_done`）才決定**：

- `i_pkt_is_err`（FCS 錯誤等）時不更新狀態、不送回應，FIFO 照樣寫一筆；寫入的值是 PSN 判斷分支的結果 `pkt_err`，PSN 正確的封包寫入 0，不一定是「錯誤」。
- 決定與狀態回寫在同一拍完成：`sts_ram_wren` 時 RAM 位址切到寫入位址。
- 狀態 RAM 每筆 50 bit：`[23:0]` 期望 PSN、`[47:24]` MSN、`[48]` 已送過 NAK、`[49]` 已初始化。`N_QP` 筆，用分散式 RAM，reset 清 0。

NAK 只送一次：送出 NAK 或 RNR NAK 後設 `has_nacked`，之後同一個 QP 的錯誤都不再回應，直到下一個依序封包被 ACK（`is_nacked` 在 ACK 時清 0）。

### 回應封包

`vec_to_axis` 送出 58 byte header，經 `roce_icrc` 附加 ICRC，再進輸出 `axis_buffer`。

| 層 | 欄位 | 值 |
|---|---|---|
| Ethernet | dest / src | 請求的 src / dest MAC（對調） |
| IPv4 | 版本、DSCP、ID、flags、TTL、protocol | **從請求複製** |
| | total length | 48（UDP 8 + BTH 12 + AETH 4 + ICRC 4 + IP 20） |
| | checksum | 增量更新：`請求的 checksum + 請求的 length − 48`，再折回進位 |
| | src / dest IP | 對調 |
| UDP | 埠 | **不對調**（兩邊都是 4791）；checksum 0 |
| BTH | opcode | `0x11`（RC Acknowledge） |
| | dest QP | QP RAM（`0x0000_3000` 起）的 `[23:0]`：host 端 QP。**只有 2 個 word**：`u_host_qp_ram` 固定 `R_CTRL = 2`，與 `N_QP` 無關。內部讀取位址 `i_addr` 只有 `$clog2(2) = 1` bit，`sif_idx` 被截成最低位，所以 SIF TX 2、3 會讀到 SIF TX 0、1 的 host QP 與 RNR timer；APB 寫入 word 2 以上則回 `pslverr` / `0xBADADD12`。 |
| | PSN | 狀態 RAM 中的期望 PSN：ACK 時等於被確認封包的 PSN；NAK 時是 HSB 期望的下一個 PSN |
| AETH | syndrome | 見下表 |
| | MSN | 更新後的 MSN（每個 `*_LAST` / `*_ONLY` 封包加 1） |

| 類型 | syndrome[7:5] | syndrome[4:0] |
|---|---|---|
| ACK | 0 | `1F`（credit 不使用） |
| RNR NAK | 1 | QP RAM 的 `[28:24]`（RNR timer） |
| NAK | 3 | 0（PSN sequence error） |

## 暫存器

[暫存器位址與欄位](roce_ack-regs.md)：`u_host_qp_ram`，共 1 個暫存器。

## 相關

被誰使用：[`rx_parser`](README.md)（`u_roce_ack`）
