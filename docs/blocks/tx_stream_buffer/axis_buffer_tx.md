# `axis_buffer_tx`

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › **`axis_buffer_tx`**（`u_axis_tx_buffer`）

## 功能綜觀

TX 方向的封包緩衝（`tx_stream_buffer` 使用），結構與 `axis_buffer` 類似：寬度轉換 → FIFO → 暫存 → 寬度轉換，並輸出 FIFO 水位給上層做預填與 PAUSE 判斷。

## 方塊圖

[![axis_buffer_tx block view](axis_buffer_tx.svg)](axis_buffer_tx.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_in_gearbox` | [`axis_gearbox`](../lib/axis_gearbox.md) | 輸入端的寬度轉換。 |
| `axis_buffer_cdc` | [`dc_fifo_stub`](../lib/dc_fifo_stub.md) | `DUAL_CLOCK = 1` 時的資料 FIFO（雙時脈），並輸出水位與計數。 |
| `axis_buffer_sc` | [`sc_fifo`](../lib/sc_fifo.md) | `DUAL_CLOCK = 0` 時的資料 FIFO（單時脈）。 |
| `u_pkt_cnt_sync` | [`pulse_sync`](../lib/pulse_sync.md) | 寫入端每收完一個封包產生脈衝，同步到讀出端計數。 |
| `u_axis_reg` | [`axis_reg`](../lib/axis_reg.md) | FIFO 讀出端的暫存級。 |
| `u_axis_out_gearbox` | [`axis_gearbox`](../lib/axis_gearbox.md) | 輸出端的寬度轉換。 |
| 本層邏輯：本層邏輯 | — | TX 方向的封包緩衝控制（與 axis_buffer 類似但較簡化）。 |

### `u_axis_in_gearbox`（axis_gearbox）

輸入端的寬度轉換。

### `axis_buffer_cdc`（dc_fifo_stub）

`DUAL_CLOCK = 1` 時的資料 FIFO（雙時脈），並輸出水位與計數。

### `axis_buffer_sc`（sc_fifo）

`DUAL_CLOCK = 0` 時的資料 FIFO（單時脈）。

### `u_pkt_cnt_sync`（pulse_sync）

寫入端每收完一個封包產生脈衝，同步到讀出端計數。

### `u_axis_reg`（axis_reg）

FIFO 讀出端的暫存級。

### `u_axis_out_gearbox`（axis_gearbox）

輸出端的寬度轉換。

### 本層邏輯：本層邏輯

TX 方向的封包緩衝控制（與 axis_buffer 類似但較簡化）。(1) `gbx_axis_tkcnt` 把 `tkeep` 壓成最後有效 byte 的索引存進 FIFO，讀出時 `reg_axis_tkeep` 還原。(2) 寫入端每寫完一個封包（FIFO 寫入的最後一拍）送一個 `in_pkt_done` 脈衝到讀出端；讀出端以 `pkt_cnt` 記錄 FIFO 中的完整封包數（收到加一、送完減一）。(3) `WAIT2SEND` 模式下只有 `pkt_cnt` 大於 0（或這拍剛收到一包）時 `clear_to_send` 才成立；不啟用時永遠可送。`cdc_tvalid_hold` 在下游沒接受時把 `tvalid` 保持到下一拍。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `DUAL_CLOCK`

`1` 時 FIFO 用 `dc_fifo_stub`（雙時脈），`0` 時用 `sc_fifo`（單時脈）。`tx_stream_buffer` 傳入 `DUAL_CLOCK = 1`。

| 條件 | 產生的子區塊 |
|---|---|
| `DUAL_CLOCK == 1` | `axis_buffer_cdc`（dc_fifo_stub） |
| `DUAL_CLOCK == 0` | `axis_buffer_sc`（sc_fifo） |

設定值：

- `DUAL_CLOCK` 預設 `0`
- `tx_stream_buffer` 的 `u_axis_tx_buffer` 傳入 `1`

## 相關

被誰使用：[`tx_stream_buffer`](README.md)（`u_axis_tx_buffer`）
