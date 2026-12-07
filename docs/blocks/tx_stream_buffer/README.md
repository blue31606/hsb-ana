# `tx_stream_buffer`

位置：[`HOLOLINK_top`](../README.md) › **`tx_stream_buffer`**（`u_tx_stream_buffer`）

## 功能綜觀

每個 sensor TX 一份，把 host 時脈下以封包突發到達的資料，轉成感測器時脈下連續輸出的串流。

資料先寫入雙時脈 FIFO，預填到 almost-full 後才開始輸出；FIFO 到 almost-full 時要求 host 暫停（PAUSE），降到 almost-empty 時解除。另記錄水位與溢位、欠位狀態。

## 方塊圖

[![tx_stream_buffer block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_sensor_tx_data_regs` | [`s_apb_reg`](../lib/s_apb_reg.md) | 本模組的 APB 暫存器：輸出致能、pause 致能、軟體門檻、pause 對應的 host 埠、pause quanta |
| `u_afull_seen_sync` | [`data_sync`](../lib/data_sync.md) | 把「已預填到 almost-full」旗標從 HIF 時脈同步到感測器時脈 |
| `u_axis_tx_buffer` | [`axis_buffer_tx`](axis_buffer_tx.md) | 雙時脈資料 FIFO：HIF 時脈寫入、感測器時脈讀出，並做寬度轉換（`HOST_DWIDTH` → `SENSOR_DWIDTH`） |
| `u_dbg_en_sync` | [`data_sync`](../lib/data_sync.md) | 把 debug 輸出致能同步到感測器時脈 |
| 本層邏輯：水位門檻・預填・PAUSE 遲滯 | — | 緩衝門檻、預填與 pause 遲滯：FIFO 高於門檻時發出 pause 請求，低於下限才解除（`afull_seen`）。 |

### `u_sensor_tx_data_regs`（s_apb_reg）

本模組的 APB 暫存器：輸出致能、pause 致能、軟體門檻、pause 對應的 host 埠、pause quanta；狀態字為水位與溢位記錄。

### `u_afull_seen_sync`（data_sync）

把「已預填到 almost-full」旗標從 HIF 時脈同步到感測器時脈；同步後才允許 FIFO 讀出。

### `u_axis_tx_buffer`（axis_buffer_tx）

雙時脈資料 FIFO：HIF 時脈寫入、感測器時脈讀出，並做寬度轉換（`HOST_DWIDTH` → `SENSOR_DWIDTH`）；目前的資料量 `buffer_count` 給本層邏輯。

### `u_dbg_en_sync`（data_sync）

把 debug 輸出致能同步到感測器時脈；為 1 時不等預填直接放行 FIFO 輸出。

### 本層邏輯：水位門檻・預填・PAUSE 遲滯

緩衝門檻、預填與 pause 遲滯：FIFO 高於門檻時發出 pause 請求，低於下限才解除（`afull_seen`）。

詳細說明見「[水位門檻・預填・PAUSE 遲滯](tx_stream_buffer-logic.md)」。

## 運作機制

時脈：寫入 `i_hif_clk`、讀出 `i_sif_clk`、暫存器 `i_apb_clk`。

### FIFO

`axis_buffer_tx` 是 `lib_axis/axis_buffer` 的修改版（檔頭註解 ）：

- 沒有 `WAIT2SEND`：不等整包，資料進來就可以出去。
- 輸入端 `gbx_axis_tready` 綁 1：不能背壓。FIFO 滿時 `dc_fifo` 的 `wr_en = wr & ~full` 直接丟掉 beat。
- 寬度轉換：中間 FIFO 的寬度取兩端較寬者。HOST 較寬時（CPNX100：64 → 32），轉換在 FIFO **之後**做，FIFO 吸收寬度差帶來的速率差。
- `tkeep` 在 FIFO 裡存成「最高有效 byte 的 index」，假設 `tkeep` 是連續的低位 1。
- 讀出端有 `axis_reg` skid buffer，讓 `tvalid` 不會因為 FIFO 讀取延遲而斷續。

### 預填與輸出閘控

```systemverilog
assign axis_buffer_tx_tready = (afull_seen_sync & i_axis_tready) || dbg_ena_output_sync;
assign o_axis_tvalid         = afull_seen_sync & axis_buffer_tvalid;
```

`afull_seen`：

| 條件 | `afull_seen` |
|---|---|
| `tx_data_output_ena = 0` | 清 0 |
| `tx_data_output_ena = 1` 且 `buffer_afull` | 設 1，之後保持 |

所以啟用後，FIFO 第一次達到 almost full 才開始輸出，之後就算水位下降也繼續輸出（不會再等預填）。`afull_seen` 在 HIF 時脈產生，經 2 級 `data_sync` 到 SIF 時脈。

### 門檻

| | Almost full | Almost empty |
|---|---|---|
| Reset 後 | `FIFO_DEPTH − FIFO_DEPTH/4`（CPNX100：3072） | `FIFO_DEPTH/4`（1024） |
| 軟體設定 | `ctrl[1]` | `ctrl[2]` |
| 比較 | `buffer_count >= afull_thresh` | `buffer_count <= aempty_thresh` |

軟體值只在 `prog_thresh_ena`（`ctrl[0][2]`）**上升緣**載入。`buffer_count` 是寫入端（HIF）計數。

### Pause

```systemverilog
if (pause_ena) begin
  if (buffer_afull)       pause <= 1'b1;
  else if (buffer_aempty) pause <= 1'b0;
end else pause <= 0;
assign o_eth_pause    = {NUM_HOSTS{pause}} & host_pause_mapping;
assign o_stx_is_ready = !pause;
```

遲滯：到 almost full 開始 pause，降到 almost empty 才解除。

`HOLOLINK_top` 把所有 SIF TX 的 `o_eth_pause` 依 host 埠 OR 起來，每個 host 埠一個 `pause_gen`。

### `pause_gen`

- 產生 802.3x PAUSE：dest `01:80:C2:00:00:01`、EtherType `0x8808`、opcode `0x0001`、補到 60 byte。
- `i_start` 期間依 quanta 倒數（每 quanta = 512 bit time，換算成時脈數），倒數完再送一次，維持 pause。
- `i_start` 從 1 變 0 時送 quanta = 0 的 PAUSE，通知對方恢復。
- quanta：`ctrl[4][15:0]` 的值沒有改變過時用 `0xFFFF`（寫入與 reset 值相同的 0 不算改變），寫過後用 `ctrl[4][15:0]`。

### 統計

| 統計 | 更新條件 |
|---|---|
| `high_watermark` | 啟用後的最大 `buffer_count` |
| `low_watermark` | `afull_seen` 後的最小值；碰到 0 時重設為全 1 |
| `saw_overflow` | `afull_seen` 且 `buffer_count == FIFO_DEPTH − 1` |
| `saw_underflow` | `afull_seen` 且 `buffer_count == 0` |

`tx_data_output_ena = 0` 或 `stat_rst` 時清除。

### 時序

![tx_stream_buffer 時序](../timing/tx_stream_buffer.svg)

預設門檻、`pause_ena = 1` 的示意。依 RTL 推導，未經模擬。重點：

- 輸出在 `afull_seen_sync` 拉高後才開始（第 11 拍），比 `afull_seen` 晚 2 個 SIF 時脈。
- Pause 從第 11 拍到第 21 拍：中間 `buffer_afull` 掉下又拉起都不影響，直到 `buffer_aempty` 才解除。

## 暫存器

[暫存器位址與欄位](tx_stream_buffer-regs.md)：`u_sensor_tx_data_regs`，共 8 個暫存器。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_tx_stream_buffer`）
