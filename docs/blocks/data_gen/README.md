# `data_gen`

位置：[`HOLOLINK_top`](../README.md) › **`data_gen`**（`u_sen_rx_data_gen`）

## 功能綜觀

每個 sensor RX 一份的測試資料產生器（定義 `SIF_RX_DATA_GEN` 時存在）。

依暫存器設定產生 PRBS 或遞增資料，可與 PPS 同步開始；暫存器選擇後取代感測器輸入送進 `packetizer_top`，用來在沒有感測器時測試資料路徑。

## 方塊圖

[![data_gen block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_s_data_gen_apb_reg` | [`s_apb_reg`](../lib/s_apb_reg.md) | 資料產生器的 APB 暫存器：模式、長度、致能，以及 `o_data_gen_axis_mux`（是否以產生器取代感測器輸入）。 |
| `u_prbs_lfsr_hc` | [`prbs_lfsr_hc`](prbs_lfsr_hc.md) | PRBS 產生器：每拍依目前狀態算出下一組 `DATA_WIDTH` 位元的偽隨機資料。 |
| `u_axis_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | 產生的資料先存入緩衝，再以 AXIS 輸出到 `o_axis_*`。 |
| 本層邏輯：本層邏輯 | — | 測試資料產生器的狀態機（`i_sif_clk`）。 |

### `u_s_data_gen_apb_reg`（s_apb_reg）

資料產生器的 APB 暫存器：模式、長度、致能，以及 `o_data_gen_axis_mux`（是否以產生器取代感測器輸入）。

### `u_prbs_lfsr_hc`（prbs_lfsr_hc）

PRBS 產生器：每拍依目前狀態算出下一組 `DATA_WIDTH` 位元的偽隨機資料。

### `u_axis_buffer`（axis_buffer）

產生的資料先存入緩衝，再以 AXIS 輸出到 `o_axis_*`。

### 本層邏輯：本層邏輯

測試資料產生器的狀態機（`i_sif_clk`）。IDLE：在 PPS 同步模式下等 `pps` 且已致能才開始，否則等致能位元的上升沿。GEN_DATA：用 `output_div_cnt` 累加 `output_div` 做速率分頻——累加器最高位翻轉（`div_msb != div_msb_r`）時才送一拍（`output_ena`），每送一拍 `data_gen_counter` 加 `W_KEEP` byte；計數達 `data_gen_size` 且非連續模式時送 `tlast` 進 DONE；致能被關掉時也立即送 `tlast` 收尾。DONE 等下游接受後回 IDLE。PRBS 模式下 `crc`（31 bit LFSR，種子 `prbs_seed`，在致能上升沿載入）每送一拍前進一次，輸出取 `crc_next` 的反相當資料；`tkeep` 在送資料時全 1，`tuser` 固定 0。

## 運作機制

狀態機 `IDLE → GEN_DATA → DONE`：

1. `data_gen_ena` 上升緣進入 `GEN_DATA`。
2. 速率控制：`output_div_cnt += output_rate`，bit 16（模擬時 bit 4）每次翻轉（0→1 或 1→0）就輸出一拍，bit 16 每累加 2¹⁶ 翻轉一次，所以輸出速率 ≈ `output_rate / 2^16` 拍/時脈，`output_rate` 接近 `0xFFFF` 時約每拍輸出。
3. 非連續模式：累計輸出 `data_gen_size` byte 後送 `tlast`，回到 `IDLE`。連續模式（`ena[1]`）：持續輸出直到 `data_gen_ena` 清 0。
4. 資料：
   - PRBS（`mode = 0`）：16-bit PRBS（seed 取 `prbs_seed[30:0]`），整個匯流排由同一個值加上段落 index 組成（`prbs + k`）。
   - 計數（`mode = 1`）：每 16-bit 一個遞增值。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只改變本模組自己邏輯的條件：定義了 `SIMULATION`、`else`：未定義 SIMULATION。

設定值：

- `SIMULATION`：各板級都未定義

## 暫存器

[暫存器位址與欄位](data_gen-regs.md)：`u_s_data_gen_apb_reg`，共 7 個暫存器。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_sen_rx_data_gen`）
