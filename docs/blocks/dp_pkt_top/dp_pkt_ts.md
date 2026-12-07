# `dp_pkt_ts`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **`dp_pkt_ts`**（`u_dp_pkt_ts`）

## 功能綜觀

frame 開始時間戳的收集，位於 `dp_pkt_top` 內。各輸入的 SOF 到來時記下當時的 PTP 時間，依優先權逐一寫入時間戳 RAM；header FSM 以輸入編號讀出，放進 metadata 封包。

## 方塊圖

[![dp_pkt_ts block view](dp_pkt_ts.svg)](dp_pkt_ts.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_fifo` | [`reg_fifo`](../lib/reg_fifo.md) | 暫存各輸入的 SOF 請求與當時的 PTP 時間。 |
| `u_priority_arb` | [`priority_arb`](../lib/priority_arb.md) | 多個輸入同時有 SOF 時，依編號優先順序逐一寫入 RAM。 |
| `u_dp_ram` | [`dp_ram`](../lib/dp_ram.md) | 時間戳 RAM：每個輸入一格，寫入 SOF 時的 PTP 時間 |
| 本層邏輯：本層邏輯 | — | PTP 時間戳的收集與分配。 |

### `u_reg_fifo`（reg_fifo）

暫存各輸入的 SOF 請求與當時的 PTP 時間。

### `u_priority_arb`（priority_arb）

多個輸入同時有 SOF 時，依編號優先順序逐一寫入 RAM。

### `u_dp_ram`（dp_ram）

時間戳 RAM：每個輸入一格，寫入 SOF 時的 PTP 時間；header FSM 以 `i_ptp_sel` 讀出。

### 本層邏輯：本層邏輯

PTP 時間戳的收集與分配。多個來源的時間戳先排進 `u_reg_fifo`；FIFO 不空時取出一筆，把它的請求位元（`req`）交給 `u_priority_arb`，依優先權逐一服務：每次授權（`gnt`）就把時間戳寫進 `u_dp_ram` 中該輸入的位置（`ram_wr_addr = gnt_idx`）並清掉該請求，全部服務完才彈出 FIFO。RAM 每個輸入有兩格（ping-pong）：`wr_ptr[j]` 每寫一次前進，讀取端（`i_ram_rd`、`i_ptp_sel` 指定輸入）用 `rd_ptr[j]` 前進，兩個指標的最低位（`lsb_wr` / `lsb_rd`）組成 RAM 位址，讓寫入與讀出可以交錯而不覆蓋。

## 相關

被誰使用：[`dp_pkt_top`](README.md)（`u_dp_pkt_ts`）
