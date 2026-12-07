# `tx_stream_buffer`：水位門檻・預填・PAUSE 遲滯

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › **水位門檻・預填・PAUSE 遲滯**

## 概要

**緩衝門檻、預填與 pause 遲滯**：FIFO 高於門檻時發出 pause 請求，低於下限才解除（`afull_seen`）。

## 運作

### 控制暫存器欄位

| 欄位 | 名稱 | 作用 |
|---|---|---|
| `ctrl_reg[0][0]` | `tx_data_output_ena` | 允許輸出；為 0 時 seen 旗標、水位與溢位記錄全部清除 |
| `ctrl_reg[0][1]` | `pause_ena` | 允許產生 pause |
| `ctrl_reg[0][2]` | `prog_thresh_ena` | 上升沿時載入軟體門檻 |
| `ctrl_reg[0][4]` | `stat_rst` | 清除水位與溢位記錄 |
| `ctrl_reg[0][8]` | `dbg_ena_output` | 同步到 sensor 時脈後直接放行 FIFO 輸出 |
| `ctrl_reg[1]` / `[2]` | `sw_almost_full_thresh` / `sw_almost_empty_thresh` | 軟體門檻 |
| `ctrl_reg[3]` | `host_pause_mapping` | 哪些 host 埠收到 pause |
| `ctrl_reg[4][15:0]` | pause quanta | 寫過（值改變過）之後 `o_pause_quanta` 用這個值，否則為 `16'hFFFF` |

#### 門檻與旗標（`i_hif_clk`）

- **門檻 reset 值**：almost-full = `FIFO_DEPTH × 3/4`，almost-empty = `FIFO_DEPTH / 4`；`prog_thresh_ena` 上升沿時換成軟體值。
- `buffer_afull = buffer_count >= almost_full_thresh`，`buffer_aempty = buffer_count <= almost_empty_thresh`（各打一拍）。
- **`afull_seen`**：輸出允許期間第一次到 almost-full 後保持 1，直到 `tx_data_output_ena` 清 0；經 `u_afull_seen_sync` 同步到 sensor 時脈。

#### 預填

`axis_buffer_tx_tready = (afull_seen_sync & i_axis_tready) || dbg_ena_output_sync`：FIFO 第一次填到 almost-full 之前不讀出（預填），之後依 sensor 端 `tready` 讀出；debug 位元可直接放行。

#### Pause 遲滯

**`pause_ena` 時：`buffer_afull` → `pause = 1`；`buffer_aempty` → `pause = 0`；介於兩門檻之間保持原值。** `o_eth_pause = pause` 送到 `host_pause_mapping` 為 1 的 host 埠，`o_stx_is_ready = !pause` 回給 `rx_parser`。

#### 統計

| 狀態暫存器 | 內容 |
|---|---|
| `stat_reg[0]` | `high_watermark`：輸出允許後 `buffer_count` 的最大值 |
| `stat_reg[1]` | `low_watermark`：`afull_seen` 之後的最小值；計數歸 0 時重設為全 1 |
| `stat_reg[2]` | `{saw_overflow, saw_underflow}`：`afull_seen` 之後計數到達 `FIFO_DEPTH-1` / 0 |

另有 `second_cnt`：APB 時脈下每 `HALF_SECOND` 拍翻轉一次 `heartbeat`。
