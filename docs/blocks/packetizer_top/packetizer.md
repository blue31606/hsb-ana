# `packetizer`

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **`packetizer`**（`packetizer_inst`）

## 功能綜觀

`PACKETIZER_ENABLE = 1` 時的可程式化資料路徑，位於 `packetizer_top` 內。

保留最近 `NUM_CYCLES` 拍輸入（`din_pipe`），依設定 RAM 每一列的內容：以排序網路置換各拍的位元單位、決定每個輸出區段取哪一拍、決定寫入哪個 VP。設定 RAM 由 APB 寫入，排程 FSM 每拍給出列號。

## 方塊圖

[![packetizer block view](packetizer.svg)](packetizer.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `sort_inst` | [`odd_even_gen`](odd_even_gen.md) | 每個保留拍（`NUM_CYCLES` 個）一份的排序網路… |
| `vp_inst` | [`virtual_port`](virtual_port.md) | 每個 VP 一份的 `virtual_port`：依設定 RAM 的 VP 欄位決定這拍是否寫入，寫入重排後的資料並跨到 HIF 時脈。 |
| 本層邏輯：輸入歷史 din_pipe | — | 排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列… |
| 本層邏輯：設定 RAM | — | 排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列… |

### `sort_inst`（odd_even_gen）

每個保留拍（`NUM_CYCLES` 個）一份的排序網路：依設定 RAM 的 `sort_sel` 置換該拍的 `SORT_RESOLUTION` 單位。只在 `SORT_ENABLE = 1` 時存在。

### `vp_inst`（virtual_port）

每個 VP 一份的 `virtual_port`：依設定 RAM 的 VP 欄位決定這拍是否寫入，寫入重排後的資料並跨到 HIF 時脈。

### 本層邏輯：輸入歷史 din_pipe

排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 `PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 [packetizer_raw10](../timing/packetizer_raw10.svg)。

詳細說明見「[輸入歷史 din_pipe](packetizer-prog.md)」。

### 本層邏輯：設定 RAM

排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 `PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 [packetizer_raw10](../timing/packetizer_raw10.svg)。

詳細說明見「[設定 RAM](packetizer-prog.md)」。

## 運作機制

各機制的說明頁：

- [排程與設定 RAM](packetizer-prog.md)：排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列…

| 組 | 每列位元數 | 讀取時機 |
|---|---|---|
| CLEAR（cycle select） | `(DIN_WIDTH / SORT_RESOLUTION) × ⌈log2(NUM_CYCLES + 1)⌉` | 取 `ram_addr_pipe[PACK_PIPE_COUNT − 1]`，`pipe[0]` 已晚 1 拍，所以實際延遲 `PACK_PIPE_COUNT` 拍（與排序網路輸出對齊） |
| SORT | `CTRL_WIDTH_SORT × NUM_CYCLES` | 目前列號（選擇訊號隨資料在排序網路中一起前進） |
| VP | `CTRL_WIDTH_VP × VP_COUNT` | 同 CLEAR，延遲 `PACK_PIPE_COUNT` 拍 |

各板級的實際配置（由參數計算）：

| 板級 / SIF | DIN / RES / VP_SIZE / NUM_CYCLES / VP | 排序開關 | 級數 | 管線 | CLEAR / SORT / VP RAM 數 | 總 RAM | 完整寫入次數 |
|---|---|---|---|---|---|---|---|
| CPNX100 SIF 0、1 | 64 / 2 / 64 / 3 / 2 | 191 | 15 | 4 | 2 / 18 / 1 | 21 | 336 |
| NV MIPI 參考 | 64 / 2 / 64 / 3 / 1 | 191 | 15 | 4 | 2 / 18 / 1 | 21 | 336 |
| Terasic S10（512-bit，預設） | 512 / 16 / 128 / 1 / 4 | 191 | 15 | 4 | 1 / 6 / 1 | 8 | 128 |

（CPNX100 SIF 2 是 32-bit，`SIF_RX_PACKETIZER_EN = 0`，只有 bypass VP。）

**輸入歷史**：`din_pipe[0..NUM_CYCLES−1]` 是移位暫存器，`adv_pipe = din_valid && (!din_stall || din_wait)` 時前移；`WAIT` 期間即使 stall 也前移，用來累積歷史。

**排序網路**：每個歷史拍各一個 `odd_even_gen`。它照 Batcher odd-even merge sort 的結構產生交換點，但每個交換點由一個設定位元控制，而不是比較大小。任何排序網路在適當的「比較結果」下都能實現任意置換，所以這是一個可實現任意置換的網路。每 3 級插一級暫存器；`bypass`（beat 的 `tuser[0]`）隨管線前進，為 1 時所有交換點不動作。

**Cycle select**：每個 `SORT_RESOLUTION` 寬的輸出單位，從第 `cycle_sel − 1` 個歷史拍的排序結果取值；`cycle_sel = 0` 輸出 0。bypass beat 直接取第 0 拍的排序結果。

**VP 寫入**：

| 條件 | `vp_ctrl` |
|---|---|
| `CTRL_WIDTH_VP == 2` 且 `W_USER > 2` | `commit = (tuser[3:2] == VP 編號)`；bypass beat 一律寫 VP 0 |
| `duplicate = 1` | `'b1`（數值 1，不是全 1）= `{select = 0, commit = 1}`：每個 VP 都寫入 slice 0，也就是和 VP 0 相同的資料 |
| bypass beat | VP 0 寫 `{select = 0, commit = 1}` |
| 其他 | VP RAM 該列的值 |

bypass 的副作用：`VP_SIZE < DIN_WIDTH` 時，bypass beat 只把 `din[VP_SIZE−1:0]` 寫進 VP 0，上半部被丟掉。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `SORT_ENABLE`

| 值 | RTL 行為 |
|---|---|
| `1` | 每個 cycle（`NUM_CYCLES` 個）產生一個 `odd_even_gen` 排序網路；`sort_sel` 取自 schedule RAM 的第 2 個欄位。輸出每個 `SORT_RESOLUTION` 寬的區段由 `cycle_sel`（RAM 第 1 個欄位）決定：`0` 清為 0，`n` 取第 `n-1` 個 cycle 的排序結果；`tuser[0]`（bypass）時直接取第 0 個排序器的輸出。 |
| `0` | 不產生排序器，`sort_dout` 只是 `sort_din[0]` 打一拍。 |

`packetizer_top` 傳入的是 `SORT_ENABLE_INT = (SORT_RESOLUTION == DIN_WIDTH) ? 0 : SORT_ENABLE`：解析度等於整個輸入寬度時排序沒有意義，排序器不產生。

| 條件 | 產生的子區塊 |
|---|---|
| `SORT_ENABLE == 1` | `sort_inst`（odd_even_gen） |

只改變本模組自己邏輯的條件：以上條件都不成立（`else`）。

設定值：

- `SORT_ENABLE` 預設 `1`
- `packetizer_top` 的 `packetizer_inst` 傳入 `SORT_ENABLE_INT`

### `CTRL_WIDTH_VP` / `W_USER`

`CTRL_WIDTH_VP == 2` 且 `W_USER > 2` 時，每個 VP 的寫入選擇改由 `tuser[3:2]` 等於 VP 編號決定；否則由 schedule RAM 的 VP 欄位決定，`duplicate` 為 1 時所有 VP 都寫入。兩者在 `bp_wr_en` 時都寫 VP0。

只改變本模組自己邏輯的條件：`(CTRL_WIDTH_VP == 2) && (W_USER > 2)`、以上條件都不成立（`else`）。

設定值：

- `W_USER` 預設 `1`
- `packetizer_top` 的 `packetizer_inst` 傳入 `W_USER`

## 相關

被誰使用：[`packetizer_top`](README.md)（`packetizer_inst`）
