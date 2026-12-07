# `packetizer_static`

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **`packetizer_static`**（`packetizer_static_inst`）

## 功能綜觀

**`PACKETIZER_ENABLE = 2` 時的固定 pattern 資料路徑，位於 `packetizer_top` 內。** 

**依 `pack_scratch` 選定的 pattern ID**，從合成時產生的 catalog 查出該 pattern 的排程（列數、每列是否讀新輸入、latency）與逐位元路由；每個輸出位元固定取自最近幾拍輸入中的某一位元。不支援的 ID 走 bypass。

## 方塊圖

[![packetizer_static block view](packetizer_static.svg)](packetizer_static.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

### `u_vp`（[`virtual_port`](virtual_port.md)）

**每個 VP 一份的 `virtual_port`：寫入路由後的輸出位元，跨到 HIF 時脈輸出。**

### 本層邏輯：本層邏輯

**固定樣式（static pattern）的 packetizer。**

- `pattern_select` 經 `fixed_pattern_map` 查表，得到該樣式的參數：需要的列數、每列是否讀取新輸入的 `pattern_ld_arr`、最大列號 `pattern_max_addr`、延遲 `pattern_latency`；樣式不在 `ENABLED_PATTERNS` 或查無此樣式時 `pattern_supported` 為 0。
- **輸入資料在 `adv_pipe`（有資料且未被 stall**，或處於 wait）時推進 `NUM_CYCLES` 級的歷史管線 `din_pipe`，`sort_dout` 依樣式從這些歷史拍中挑出位元組重新排列（bypass 時樣式 0 = 不排列）。
- `din_valid` / `din_tlast` / `pattern_cycle` 各延遲兩拍與排序結果對齊，`vp_ctrl` 標出這一拍要寫到哪個虛擬埠（第 0 個，或 `duplicate` 時全部）。
- **與可程式版的差別**：樣式寫死在 RTL，不用 RAM。

## 運作機制

| 項目 | 說明 | 原始碼 |
|---|---|---|
| 可用 pattern | `PATTERN_MASK & FIXED_PATTERN_ALL_MASK` |  |
| 歷史深度 | 所有啟用 pattern 中最大的 `NUM_CYCLES`（合成時計算） |  |
| 排程 | `IDLE` 時依 `pack_scratch[5:0]` 查表取得 `ld_arr` / `max_addr` / `latency`，進入其他狀態後鎖住直到這筆交易結束；不支援的 ID 用「每列都讀」的排程（等同 bypass） |  |
| 路由 | 每個 pattern、每列、每個輸出 bit 都是合成時決定的接線；執行時只剩「依列號選列」與「依 ID 選 pattern」兩級多工器，再打一拍 |  |
| VP | 只寫 VP 0；`duplicate` 時複製到所有 VP；VP 寬度 = `DIN_WIDTH` |  |

**列號與資料的相位**：`pattern_cycle` 延遲 2 拍（`pattern_cycle_pipe[1]`），和可程式化路徑中 SORT RAM 讀取的相位一致。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>3 組條件：ENABLED_PATTERNS / pat_id、PATTERN_ROWS、FLAT_DIN_WIDTH / PATTERN_ROWS / SELECT / row</summary>

### `ENABLED_PATTERNS` / `pat_id`

`packetizer_static` 對 64 個 pattern ID 各產生一個 generate block：

| 條件 | 產生的邏輯 |
|---|---|
| `pat_id == 0` 或 `ENABLED_PATTERNS[pat_id] = 1`，且 catalog 的 `PATTERN_ROWS == 0` | `gen_bypass`：輸出直接等於 `sorter_din` 的第一個字。 |
| 同上，`PATTERN_ROWS > 0` | `gen_routed`：每個 row、每個輸出位元由 catalog 的 `SELECT` 指定來源位元（`gen_route`）；超過 row 數或 `SELECT` 超出範圍的位元填 0（`gen_clear`）。輸出 row 由 `pattern_cycle_pipe` 選。 |
| `ENABLED_PATTERNS[pat_id] = 0` | `gen_disabled`：輸出固定為 0。 |

`ENABLED_PATTERNS` = catalog 提供的 pattern 與 `PATTERN_MASK` 的交集；`HOLOLINK_top` 以 `SIF_RX_PCK_PATTERNS`（未定義時為全 1）傳入 `PATTERN_MASK`。

**只改變本模組自己邏輯的條件**：`(pat_id == 0) || ENABLED_PATTERNS[pat_id]`、以上條件都不成立（`else`）。

### `PATTERN_ROWS`

**見上一節 `ENABLED_PATTERNS`**：catalog 的 `PATTERN_ROWS == 0` 產生 bypass，否則產生逐位元的路由。

**只改變本模組自己邏輯的條件**：`PATTERN_ROWS == 0`、以上條件都不成立（`else`）。

### `FLAT_DIN_WIDTH` / `PATTERN_ROWS` / `SELECT` / `row`

**見上一節 `ENABLED_PATTERNS`**：在 row 數內且 `SELECT < FLAT_DIN_WIDTH` 的輸出位元接到 `sorter_din[SELECT]`，其餘填 0。

**只改變本模組自己邏輯的條件**：`(row < PATTERN_ROWS) && (SELECT < FLAT_DIN_WIDTH)`、以上條件都不成立（`else`）。

</details>

## 相關

被誰使用：[`packetizer_top`](README.md)（`packetizer_static_inst`）
