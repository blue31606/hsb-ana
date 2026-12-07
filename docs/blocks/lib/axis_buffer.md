# `axis_buffer`

位置：[`HOLOLINK_top`](../README.md) › **`axis_buffer`**（`u_axis_sif_rx_buffer`）

## 功能綜觀

通用的 AXIS 封包緩衝：輸入端寬度轉換 → FIFO（單時脈或雙時脈）→ 輸出暫存 → 輸出端寬度轉換。可選擇存滿整包才送（`WAIT2SEND`）、封包間延遲（`LATENCY_CNT`）、無背壓模式。

## 方塊圖

[![axis_buffer block view](axis_buffer.svg)](axis_buffer.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_in_gearbox` | [`axis_gearbox`](axis_gearbox.md) | 輸入端的寬度轉換：`IN_DWIDTH` 轉成 FIFO 的寬度。 |
| `axis_buffer_cdc` | [`dc_fifo_stub`](dc_fifo_stub.md) | `DUAL_CLOCK = 1` 時的資料 FIFO：輸入時脈寫、輸出時脈讀。 |
| `axis_buffer_sc` | [`sc_fifo`](sc_fifo.md) | `DUAL_CLOCK = 0` 時的資料 FIFO：單一時脈。 |
| `u_pkt_cnt_sync` | [`data_sync`](data_sync.md) | `WAIT2SEND` 且雙時脈時，把寫入端的封包計數（Gray code）同步到讀出端，用來判斷 FIFO 內是否有完整封包。 |
| `latency_buffer` | [`dc_fifo_stub`](dc_fifo_stub.md) | `LATENCY_CNT > 0` 時存每個封包的延遲偏移 |
| `u_latency_cdc` | [`reg_cdc`](reg_cdc.md) | 把延遲計數從輸出時脈送回輸入時脈。 |
| `latency_buffer` | [`sc_fifo`](sc_fifo.md) | `LATENCY_CNT > 0` 時存每個封包的延遲偏移 |
| `u_axis_reg` | [`axis_reg`](axis_reg.md) | FIFO 讀出端的暫存級（可設定是否有 skid buffer）。 |
| `u_axis_out_gearbox` | [`axis_gearbox`](axis_gearbox.md) | 輸出端的寬度轉換：FIFO 寬度轉成 `OUT_DWIDTH`。 |
| 本層邏輯：本層邏輯 | — | 這段是 axis_buffer 的封包計數與延遲控制。 |

### `u_axis_in_gearbox`（axis_gearbox）

輸入端的寬度轉換：`IN_DWIDTH` 轉成 FIFO 的寬度。

### `axis_buffer_cdc`（dc_fifo_stub）

`DUAL_CLOCK = 1` 時的資料 FIFO：輸入時脈寫、輸出時脈讀。

### `axis_buffer_sc`（sc_fifo）

`DUAL_CLOCK = 0` 時的資料 FIFO：單一時脈。

### `u_pkt_cnt_sync`（data_sync）

`WAIT2SEND` 且雙時脈時，把寫入端的封包計數（Gray code）同步到讀出端，用來判斷 FIFO 內是否有完整封包。

### `latency_buffer`（dc_fifo_stub）

`LATENCY_CNT > 0` 時存每個封包的延遲偏移；雙時脈時用 `dc_fifo_stub`，單時脈時用 `sc_fifo`。

### `u_latency_cdc`（reg_cdc）

把延遲計數從輸出時脈送回輸入時脈。

### `latency_buffer`（sc_fifo）

`LATENCY_CNT > 0` 時存每個封包的延遲偏移；雙時脈時用 `dc_fifo_stub`，單時脈時用 `sc_fifo`。

### `u_axis_reg`（axis_reg）

FIFO 讀出端的暫存級（可設定是否有 skid buffer）。

### `u_axis_out_gearbox`（axis_gearbox）

輸出端的寬度轉換：FIFO 寬度轉成 `OUT_DWIDTH`。

### 本層邏輯：本層邏輯

這段是 axis_buffer 的封包計數與延遲控制。(1) `gbx_axis_tkcnt` 把 gearbox 輸出的 `tkeep` 轉成「最後一個有效 byte 的索引」，跟資料一起存進 FIFO；讀出端再把 `reg_axis_tkcnt` 還原成連續的 `reg_axis_tkeep`（索引以下全 1）——FIFO 裡只存索引，省寬度。(2) 寫入端每寫完一個封包，封包計數（Gray code）`in_pkt_cnt_gray` 打一拍成 `in_pkt_cnt_gray_r` 送到 `u_pkt_cnt_sync` 跨到讀出端；讀出端比較同步後的計數與自己的 `out_pkt_cnt_gray_nxt`，不同就表示有完整封包可讀（`packet_available`），所以輸出一律是整包。(3) `wait_latency` / `latency_cnt`：FIFO 空或剛送完一包時進入等待，計數到 `LATENCY_CNT` 才再開始讀；之後的封包用 `latency_buffer` 存下的偏移（`latency_offset_out`）接續，讓封包之間保持固定延遲。

## 運作機制

各機制的說明頁：

- [資料路徑與整包送出](axis_buffer-path.md)：寬度只在兩端轉換（輸入端放寬、輸出端縮窄），中間 FIFO 可單時脈或跨時脈

- FIFO 裡 `tkeep` 存成最高有效 byte 的 index，假設 `tkeep` 是連續低位 1。
- `WAIT2SEND`：輸入端每寫入一個 `tlast` 計數 + 1，雙時脈時以 Gray code 經 2 級同步器送到輸出端；計數不同代表有完整封包可讀。送出 `tlast` 的那一拍不預讀，所以封包間至少一拍空檔。
- `NO_BACKPRESSURE = 1`：FIFO 滿時 `sc_fifo` 丟掉 beat（`wr_en = wr & ~full`），但 `WAIT2SEND` 的封包計數 `in_pkt_cnt` 加的是 `fifo_wren && tlast`，`fifo_wren` 不看 `full`。
- `NO_BACKPRESSURE = 0` 但 `o_axis_rx_tready` 沒有接出去時（Bridge 的 host RX 緩衝）：almost full 後 `gbx_axis_tready = 0`，上游送來的 beat 不寫入，`tlast` 也不計數。

`sensor_tx/axis_buffer_tx.sv` 是它的修改版：拿掉 `WAIT2SEND`、輸入端 `tready` 綁 1、讀出端等下游 `tready` 才預讀，讓輸出 `tvalid` 連續。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `DUAL_CLOCK`

| 值 | RTL 行為 |
|---|---|
| `1` | FIFO 用 `dc_fifo_stub`（`in_clk` 寫、`out_clk` 讀）；`WAIT2SEND` 的封包計數以 Gray code 跨時脈同步；`LATENCY_CNT` 的延遲值也經一個深度 8 的 `dc_fifo_stub` 傳遞。 |
| `0` | FIFO 用 `sc_fifo`，讀寫都在 `in_clk`；封包計數與延遲值直接比較，不需同步。 |

| 條件 | 產生的子區塊 |
|---|---|
| `DUAL_CLOCK == 1` | `axis_buffer_cdc`（dc_fifo_stub） |
| `DUAL_CLOCK == 0` | `axis_buffer_sc`（sc_fifo） |
| `DUAL_CLOCK == 1` | `u_pkt_cnt_sync`（data_sync） |
| `DUAL_CLOCK == 1` | `latency_buffer`（dc_fifo_stub）、`u_latency_cdc`（reg_cdc） |
| `DUAL_CLOCK == 0` | `latency_buffer`（sc_fifo） |

只改變本模組自己邏輯的條件：以上條件都不成立（`else`）。

設定值：

- `DUAL_CLOCK` 預設 `0`
- `data_gen` 的 `u_axis_buffer` 傳入 `0`
- `ecb_rdwr_ctrl` 的 `u_axis_buffer` 傳入 `0`
- `virtual_port` 的 `axis_buffer` 傳入 `1`
- `ptp_ingress` 的 `u_axis_buffer` 傳入 `1`
- `bridge_pkt_proc` 的 `u_axis_sif_tx_buffer` 傳入 `1`
- `HOLOLINK_top` 的 `u_axis_sif_rx_buffer` 傳入 `1`

### `WAIT2SEND`

| 值 | RTL 行為 |
|---|---|
| 非 0 | 寫端計數已寫入的 tlast（`in_pkt_cnt`），讀端計數已送出的封包（`out_pkt_cnt`）；兩者不同才 `clear_to_send = 1`，也就是 FIFO 內有完整封包才開始讀；送完最後一拍時不預取下一包。 |
| `0` | `clear_to_send = 1`，FIFO 非空就讀。 |

| 條件 | 產生的子區塊 |
|---|---|
| `WAIT2SEND` | `u_pkt_cnt_sync`（data_sync） |

只改變本模組自己邏輯的條件：以上條件都不成立（`else`）。

設定值：

- `WAIT2SEND` 預設 `0`
- `data_gen` 的 `u_axis_buffer` 傳入 `0`
- `ecb_rdwr_ctrl` 的 `u_axis_buffer` 傳入 `1`
- `virtual_port` 的 `axis_buffer` 傳入 `0`
- `roce_ack` 的 `u_axis_out_buffer` 傳入 `0`
- `bridge_pkt_proc` 的 `u_axis_hif_rx_buffer` 傳入 `1`
- `bridge_pkt_proc` 的 `u_axis_hif_tx_buffer` 傳入 `1`
- `bridge_pkt_proc` 的 `u_axis_sif_tx_buffer` 傳入 `1`
- `rx_ls_parser` 的 `u_axis_buffer` 傳入 `1`
- `rx_parser` 的 `u_axis_inp_buffer` 傳入 `1`
- `rx_parser` 的 `u_axis_out_buffer` 傳入 `0`
- `HOLOLINK_top` 的 `u_axis_sif_rx_buffer` 傳入 `1`

### `LATENCY_CNT`

| 條件 | RTL 行為 |
|---|---|
| `LATENCY_CNT > 0` | 封包間插入延遲：寫端記錄每包起點的偏移，讀端每包送完後 `wait_latency = 1`，`latency_cnt` 數到 `LATENCY_CNT`（加上偏移）才放行下一包。 |
| `0` | `wait_latency = 0`，不延遲。 |

| 條件 | 產生的子區塊 |
|---|---|
| `LATENCY_CNT > 0` | `latency_buffer`（dc_fifo_stub）、`u_latency_cdc`（reg_cdc）、`latency_buffer`（sc_fifo） |

只改變本模組自己邏輯的條件：以上條件都不成立（`else`）。

設定值：

- `LATENCY_CNT` 預設 `0`

## 相關

被誰使用：[`data_gen`](../data_gen/README.md)（`u_axis_buffer`）；[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`u_axis_buffer`）；[`virtual_port`](../packetizer_top/virtual_port.md)（`axis_buffer`）；[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`u_axis_buffer`）；[`roce_ack`](../rx_parser/roce_ack.md)（`u_axis_out_buffer`）；[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_axis_hif_rx_buffer`、`u_axis_hif_tx_buffer`、`u_axis_sif_tx_buffer`）；[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_axis_buffer`）；[`rx_parser`](../rx_parser/README.md)（`u_axis_inp_buffer`、`u_axis_out_buffer`）；[`HOLOLINK_top`](../README.md)（`u_axis_sif_rx_buffer`）
