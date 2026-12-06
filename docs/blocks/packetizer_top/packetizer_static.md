# `packetizer_static`

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **`packetizer_static`**（`packetizer_static_inst`）

## 功能綜觀

`PACKETIZER_ENABLE = 2` 時的固定 pattern 資料路徑，位於 `packetizer_top` 內。

依 `pack_scratch` 選定的 pattern ID，從合成時產生的 catalog 查出該 pattern 的排程（列數、每列是否讀新輸入、latency）與逐位元路由；每個輸出位元固定取自最近幾拍輸入中的某一位元。不支援的 ID 走 bypass。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer_static.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv)（255 行）。分類：資料路徑・緩衝。

## 方塊圖

[![packetizer_static block view](packetizer_static.svg)](packetizer_static.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_vp` | [`virtual_port`](virtual_port.md) | 每個 VP 一份的 `virtual_port`：寫入路由後的輸出位元，跨到 HIF 時脈輸出。 |
| 本層邏輯「本層邏輯」 | — | 固定樣式（static pattern）的 packetizer。 |

### `u_vp`（virtual_port）

每個 VP 一份的 `virtual_port`：寫入路由後的輸出位元，跨到 HIF 時脈輸出。

- 輸入來自：本層邏輯「本層邏輯」（din_tlast_pipe_*、＋din_valid_pipe 等 3 條）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；本模組的輸出埠（vp_almost_full、vp_is_empty）
- 參數：`VP_SIZE = DIN_WIDTH`、`CTRL_WIDTH = CTRL_WIDTH_VP`、`DYNAMIC_VP = 0`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：for `gen_vp`（vp_idx < VP_COUNT）
- 原始碼：[L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L225-L232)

### 本層邏輯「本層邏輯」

固定樣式（static pattern）的 packetizer。`pattern_select` 經 `fixed_pattern_map()` 查表，得到該樣式的參數：需要的列數、每列是否讀取新輸入的 `pattern_ld_arr`、最大列號 `pattern_max_addr`、延遲 `pattern_latency`；樣式不在 `ENABLED_PATTERNS` 或查無此樣式時 `pattern_supported` 為 0。輸入資料在 `adv_pipe`（有資料且未被 stall，或處於 wait）時推進 `NUM_CYCLES` 級的歷史管線 `din_pipe`，`sort_dout` 依樣式從這些歷史拍中挑出位元組重新排列（bypass 時樣式 0 = 不排列）。`din_valid` / `din_tlast` / `pattern_cycle` 各延遲兩拍與排序結果對齊，`vp_ctrl` 標出這一拍要寫到哪個虛擬埠（第 0 個，或 `duplicate` 時全部）。與可程式版的差別：樣式寫死在 RTL，不用 RAM。

- 輸入來自：本模組的輸入埠（din 等 8 條）；埠 `din_*`（din_*）
- 輸出送往：`u_vp`（din_tlast_pipe_*、＋din_valid_pipe 等 3 條）；本模組的輸出埠（pattern_latency 等 4 條）
- 詳細說明：[本層邏輯](packetizer_static-logic.md)

## 運作細節

| 項目 | 說明 | 原始碼 |
|---|---|---|
| 可用 pattern | `PATTERN_MASK & FIXED_PATTERN_ALL_MASK` | [L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L57) |
| 歷史深度 | 所有啟用 pattern 中最大的 `NUM_CYCLES`（合成時計算） | [L66–L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L66-L86) |
| 排程 | `IDLE` 時依 `pack_scratch[5:0]` 查表取得 `ld_arr` / `max_addr` / `latency`，進入其他狀態後鎖住直到這筆交易結束；不支援的 ID 用「每列都讀」的排程（等同 bypass） | [L269–L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L269-L312)、[L108–L115](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L108-L115) |
| 路由 | 每個 pattern、每列、每個輸出 bit 都是合成時決定的接線；執行時只剩「依列號選列」與「依 ID 選 pattern」兩級多工器，再打一拍 | [L164–L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L164-L209) |
| VP | 只寫 VP 0；`duplicate` 時複製到所有 VP；VP 寬度 = `DIN_WIDTH` | [L213–L250](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L213-L250) |

列號與資料的相位：`pattern_cycle` 延遲 2 拍（`pattern_cycle_pipe[1]`），和可程式化路徑中 SORT RAM 讀取的相位一致（[L95–L97](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L95-L97)）。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `ENABLED_PATTERNS` / `pat_id`

`packetizer_static` 對 64 個 pattern ID 各產生一個 generate block：

| 條件 | 產生的邏輯 |
|---|---|
| `pat_id == 0` 或 `ENABLED_PATTERNS[pat_id] = 1`，且 catalog 的 `PATTERN_ROWS == 0` | `gen_bypass`：輸出直接等於 `sorter_din` 的第一個字。 |
| 同上，`PATTERN_ROWS > 0` | `gen_routed`：每個 row、每個輸出位元由 catalog 的 `SELECT` 指定來源位元（`gen_route`）；超過 row 數或 `SELECT` 超出範圍的位元填 0（`gen_clear`）。輸出 row 由 `pattern_cycle_pipe` 選。 |
| `ENABLED_PATTERNS[pat_id] = 0` | `gen_disabled`：輸出固定為 0。 |

`ENABLED_PATTERNS` = catalog 提供的 pattern 與 `PATTERN_MASK` 的交集；`HOLOLINK_top` 以 `SIF_RX_PCK_PATTERNS`（未定義時為全 1）傳入 `PATTERN_MASK`。

只有宣告、assign 或 always 的分支：

- `(pat_id == 0) || ENABLED_PATTERNS[pat_id]`：[L165–L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L165-L194)
- 以上條件都不成立（`else`）：[L195–L197](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L195-L197)

### `PATTERN_ROWS`

見上一節 `ENABLED_PATTERNS`：catalog 的 `PATTERN_ROWS == 0` 產生 bypass，否則產生逐位元的路由。

只有宣告、assign 或 always 的分支：

- `PATTERN_ROWS == 0`：[L170–L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L170-L172)
- 以上條件都不成立（`else`）：[L173–L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L173-L193)

### `FLAT_DIN_WIDTH` / `PATTERN_ROWS` / `SELECT` / `row`

見上一節 `ENABLED_PATTERNS`：在 row 數內且 `SELECT < FLAT_DIN_WIDTH` 的輸出位元接到 `sorter_din[SELECT]`，其餘填 0。

只有宣告、assign 或 always 的分支：

- `(row < PATTERN_ROWS) && (SELECT < FLAT_DIN_WIDTH)`：[L183–L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L183-L185)
- 以上條件都不成立（`else`）：[L186–L188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L186-L188)

## 參考

<details markdown="1"><summary>參數（5）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DIN_WIDTH` | `64` |  |
| `VP_COUNT` | `1` |  |
| `DOUT_WIDTH` | `64` |  |
| `MTU` | `1500` |  |
| `PATTERN_MASK` | `{64{1'b1}}` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`packetizer_top`](README.md) | [`packetizer_static_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L489) | `DIN_WIDTH = DIN_WIDTH`、`VP_COUNT = VP_COUNT`、`DOUT_WIDTH = DOUT_WIDTH`、`PATTERN_MASK = PATTERN_MASK`、`MTU = MTU` |

</details>

<details markdown="1"><summary>連線明細（6）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | din 等 8 條 | `din`、`din_bypass`、`din_stall`、`din_valid`、`din_wait`、`duplicate`、`pattern_cycle`、`pattern_select` |
| `din_*（輸入）` | `本層邏輯` | din_* | `din_tlast` |
| `u_vp` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_vp` | `其他（輸出）` | vp_almost_full、vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `本層邏輯` | `u_vp` | din_tlast_pipe_*<br/>＋din_valid_pipe 等 3 條 | `din_tlast_pipe`、`din_valid_pipe`、`sort_dout`、`vp_ctrl` |
| `本層邏輯` | `其他（輸出）` | pattern_latency 等 4 條 | `pattern_latency`、`pattern_ld_arr`、`pattern_max_addr`、`pattern_supported` |

</details>

<details markdown="1"><summary>埠（25）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_sclk` | 輸入 | 1 |
| `i_srst` | 輸入 | 1 |
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `pattern_cycle` | 輸入 | `[3:0]` |
| `pattern_select` | 輸入 | `[5:0]` |
| `pattern_supported` | 輸出 | 1 |
| `pattern_ld_arr` | 輸出 | `[15:0]` |
| `pattern_max_addr` | 輸出 | `[3:0]` |
| `pattern_latency` | 輸出 | `[3:0]` |
| `vp_is_empty` | 輸出 | `[VP_COUNT-1:0]` |
| `vp_almost_full` | 輸出 | `[VP_COUNT-1:0]` |
| `din` | 輸入 | `[DIN_WIDTH-1:0]` |
| `din_valid` | 輸入 | 1 |
| `din_bypass` | 輸入 | 1 |
| `din_wait` | 輸入 | 1 |
| `din_stall` | 輸入 | 1 |
| `din_tlast` | 輸入 | 1 |
| `duplicate` | 輸入 | 1 |
| `o_axis_tvalid` | 輸出 | `[VP_COUNT-1:0]` |
| `o_axis_tlast` | 輸出 | `[VP_COUNT-1:0]` |
| `o_axis_tdata` | 輸出 | `[DOUT_WIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[DOUT_KWIDTH-1:0]` |
| `o_axis_tuser` | 輸出 | `[VP_COUNT-1:0]` |
| `i_axis_tready` | 輸入 | `[VP_COUNT-1:0]` |

</details>

被誰使用：[`packetizer_top`](README.md)（`packetizer_static_inst`）
