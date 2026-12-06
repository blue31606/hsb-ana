# `packetizer`

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **`packetizer`**（`packetizer_inst`）

## 功能綜觀

`PACKETIZER_ENABLE = 1` 時的可程式化資料路徑，位於 `packetizer_top` 內。

保留最近 `NUM_CYCLES` 拍輸入（`din_pipe`），依設定 RAM 每一列的內容：以排序網路置換各拍的位元單位、決定每個輸出區段取哪一拍、決定寫入哪個 VP。設定 RAM 由 APB 寫入，排程 FSM 每拍給出列號。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv)（280 行）。分類：封包資料路徑。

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
| 本層邏輯「輸入歷史 din_pipe」 | — | 排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列… |
| 本層邏輯「設定 RAM」 | — | 排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列… |

### `sort_inst`（odd_even_gen）

每個保留拍（`NUM_CYCLES` 個）一份的排序網路：依設定 RAM 的 `sort_sel` 置換該拍的 `SORT_RESOLUTION` 單位。只在 `SORT_ENABLE = 1` 時存在。

- 輸入來自：本層邏輯「輸入歷史 din_pipe」（sort_din、tuser_pipe）；本層邏輯「設定 RAM」（sort_sel）
- 輸出送往：`vp_inst`（sort_dout）
- 參數：`D_WIDTH = DIN_WIDTH`、`PIPE_DEPTH = SORT_PIPE_DEPTH`、`SEL_WIDTH = CTRL_WIDTH_SORT`、`RESOLUTION = SORT_RESOLUTION`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：if（SORT_ENABLE == 1）；for `sort_inst_gen`（k1<NUM_CYCLES）
- 原始碼：[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L196-L203)

### `vp_inst`（virtual_port）

每個 VP 一份的 `virtual_port`：依設定 RAM 的 VP 欄位決定這拍是否寫入，寫入重排後的資料並跨到 HIF 時脈。

- 輸入來自：本模組的輸入埠（vp_ctrl）；`sort_inst`（sort_dout）；本層邏輯「輸入歷史 din_pipe」（din_tlast_pipe_*、＋din_valid_pipe）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；本模組的輸出埠（vp_almost_full、vp_is_empty）
- 參數：`VP_SIZE = VP_SIZE_VEC[i[1:0]]`、`RESOLUTION = SORT_RESOLUTION`、`CTRL_WIDTH = CTRL_WIDTH_VP`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：for `VP`（i<VP_COUNT）
- 原始碼：[L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L249-L257)

### 本層邏輯「輸入歷史 din_pipe」

排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 `PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 [packetizer_raw10](../timing/packetizer_raw10.svg)。

- 輸入來自：本模組的輸入埠（din 等 4 條）；埠 `din_*`（din_*）
- 輸出送往：`vp_inst`（din_tlast_pipe_*、＋din_valid_pipe）；`sort_inst`（sort_din、tuser_pipe）
- 詳細說明：[輸入歷史 din_pipe](packetizer-prog.md)

### 本層邏輯「設定 RAM」

排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 `PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 [packetizer_raw10](../timing/packetizer_raw10.svg)。

- 輸入來自：本模組的輸入埠（ram_addr 等 3 條）
- 輸出送往：`sort_inst`（sort_sel）
- 詳細說明：[設定 RAM](packetizer-prog.md)

## 運作細節

機制專頁：

- [排程與設定 RAM](packetizer-prog.md)：排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列…

| 組 | 每列位元數 | 讀取時機 |
|---|---|---|
| CLEAR（cycle select） | `(DIN_WIDTH / SORT_RESOLUTION) × ⌈log2(NUM_CYCLES + 1)⌉` | 取 `ram_addr_pipe[PACK_PIPE_COUNT − 1]`，`pipe[0]` 已晚 1 拍，所以實際延遲 `PACK_PIPE_COUNT` 拍（與排序網路輸出對齊） |
| SORT | `CTRL_WIDTH_SORT × NUM_CYCLES` | 目前列號（選擇訊號隨資料在排序網路中一起前進） |
| VP | `CTRL_WIDTH_VP × VP_COUNT` | 同 CLEAR，延遲 `PACK_PIPE_COUNT` 拍 |

各板級的實際配置（由參數計算，並與 testbench 的 `pack_vp_ram_index()` 公式一致）：

| 板級 / SIF | DIN / RES / VP_SIZE / NUM_CYCLES / VP | 排序開關 | 級數 | 管線 | CLEAR / SORT / VP RAM 數 | 總 RAM | 完整寫入次數 |
|---|---|---|---|---|---|---|---|
| CPNX100 SIF 0、1 | 64 / 2 / 64 / 3 / 2 | 191 | 15 | 4 | 2 / 18 / 1 | 21 | 336 |
| NV MIPI 參考 | 64 / 2 / 64 / 3 / 1 | 191 | 15 | 4 | 2 / 18 / 1 | 21 | 336 |
| Terasic S10（512-bit，預設） | 512 / 16 / 128 / 1 / 4 | 191 | 15 | 4 | 1 / 6 / 1 | 8 | 128 |

（CPNX100 SIF 2 是 32-bit，`SIF_RX_PACKETIZER_EN = 0`，只有 bypass VP。）

**輸入歷史**（[L146–L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L146-L179)）：`din_pipe[0..NUM_CYCLES−1]` 是移位暫存器，`adv_pipe = din_valid && (!din_stall || din_wait)` 時前移；`WAIT` 期間即使 stall 也前移，用來累積歷史。

**排序網路**（[L193–L226](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L193-L226)、[L39–L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L39-L86)）：每個歷史拍各一個 `odd_even_gen`。它照 Batcher odd-even merge sort 的結構產生交換點，但每個交換點由一個設定位元控制，而不是比較大小。任何排序網路在適當的「比較結果」下都能實現任意置換，所以這是一個可實現任意置換的網路。每 3 級插一級暫存器；`bypass`（beat 的 `tuser[0]`）隨管線前進，為 1 時所有交換點不動作。

**Cycle select**（[L213–L217](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L213-L217)）：每個 `SORT_RESOLUTION` 寬的輸出單位，從第 `cycle_sel − 1` 個歷史拍的排序結果取值；`cycle_sel = 0` 輸出 0。bypass beat 直接取第 0 拍的排序結果。

**VP 寫入**（[L237–L277](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L237-L277)）：

| 條件 | `vp_ctrl` |
|---|---|
| `CTRL_WIDTH_VP == 2` 且 `W_USER > 2` | `commit = (tuser[3:2] == VP 編號)`；bypass beat 一律寫 VP 0 |
| `duplicate = 1` | `'b1`（數值 1，不是全 1）= `{select = 0, commit = 1}`：每個 VP 都寫入 slice 0，也就是和 VP 0 相同的資料 |
| bypass beat | VP 0 寫 `{select = 0, commit = 1}` |
| 其他 | VP RAM 該列的值 |

bypass 的副作用：`VP_SIZE < DIN_WIDTH` 時，bypass beat 只把 `din[VP_SIZE−1:0]` 寫進 VP 0，上半部被丟掉。testbench 的 `program_packetizer_passthrough()` 為此特別寫了一個「每個輸入 beat 分 `DIN/VP_SIZE` 列依序寫出」的 pattern 來取代 bypass。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `SORT_ENABLE`

| 值 | RTL 行為 |
|---|---|
| `1` | 每個 cycle（`NUM_CYCLES` 個）產生一個 `odd_even_gen` 排序網路；`sort_sel` 取自 schedule RAM 的第 2 個欄位。輸出每個 `SORT_RESOLUTION` 寬的區段由 `cycle_sel`（RAM 第 1 個欄位）決定：`0` 清為 0，`n` 取第 `n-1` 個 cycle 的排序結果；`tuser[0]`（bypass）時直接取第 0 個排序器的輸出。 |
| `0` | 不產生排序器，`sort_dout` 只是 `sort_din[0]` 打一拍。 |

`packetizer_top` 傳入的是 `SORT_ENABLE_INT = (SORT_RESOLUTION == DIN_WIDTH) ? 0 : SORT_ENABLE`：解析度等於整個輸入寬度時排序沒有意義，排序器不產生。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `SORT_ENABLE == 1` | `sort_inst`（odd_even_gen） | [L194–L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L194-L218) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L219–L223](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L219-L223)

設定值：

- `SORT_ENABLE` 預設 `1`
- `packetizer_top` 的 `packetizer_inst` 傳入 `SORT_ENABLE_INT`

### `CTRL_WIDTH_VP` / `W_USER`

`CTRL_WIDTH_VP == 2` 且 `W_USER > 2` 時，每個 VP 的寫入選擇改由 `tuser[3:2]` 等於 VP 編號決定；否則由 schedule RAM 的 VP 欄位決定，`duplicate` 為 1 時所有 VP 都寫入。兩者在 `bp_wr_en` 時都寫 VP0。

只有宣告、assign 或 always 的分支：

- `(CTRL_WIDTH_VP == 2) && (W_USER > 2)`：[L239–L242](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L239-L242)
- 以上條件都不成立（`else`）：[L243–L247](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L243-L247)

設定值：

- `W_USER` 預設 `1`
- `packetizer_top` 的 `packetizer_inst` 傳入 `W_USER`

## 參考

<details markdown="1"><summary>參數（13）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DIN_WIDTH` | `64` |  |
| `SORT_ENABLE` | `1` |  |
| `SORT_RESOLUTION` | `2` |  |
| `PIPE_DEPTH` | `3` |  |
| `VP_COUNT` | `1` |  |
| `VP_SIZE` | `32` |  |
| `DOUT_WIDTH` | `64` |  |
| `LUT_RAM` | `1` |  |
| `NUM_CYCLES` | `3` |  |
| `DYNAMIC_VP` | `1` |  |
| `MIXED_VP_SIZE` | `1` |  |
| `MTU` | `1500` |  |
| `W_USER` | `1` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`packetizer_top`](README.md) | [`packetizer_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L531) | `DIN_WIDTH = DIN_WIDTH`、`SORT_ENABLE = SORT_ENABLE_INT`、`SORT_RESOLUTION = SORT_RESOLUTION`、`PIPE_DEPTH = PIPE_DEPTH`、`VP_COUNT = VP_COUNT`、`VP_SIZE = VP_SIZE`、`DOUT_WIDTH = DOUT_WIDTH`、`NUM_CYCLES = NUM_CYCLES`、`DYNAMIC_VP = DYNAMIC_VP`、`MIXED_VP_SIZE = MIXED_VP_SIZE`、`W_USER = W_USER`、`MTU = MTU` |

</details>

<details markdown="1"><summary>連線明細（10）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `輸入歷史 din_pipe` | din 等 4 條 | `din`、`din_stall`、`din_valid`、`din_wait` |
| `其他（輸入）` | `設定 RAM` | ram_addr 等 3 條 | `ram_addr`、`ram_wr`、`ram_wr_data` |
| `din_*（輸入）` | `輸入歷史 din_pipe` | din_* | `din_tlast`、`din_tuser` |
| `其他（輸入）` | `vp_inst` | vp_ctrl | `vp_ctrl` |
| `vp_inst` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `sort_inst` | `vp_inst` | sort_dout | `sort_dout` |
| `vp_inst` | `其他（輸出）` | vp_almost_full、vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `輸入歷史 din_pipe` | `vp_inst` | din_tlast_pipe_*<br/>＋din_valid_pipe | `din_tlast_pipe`、`din_valid_pipe` |
| `輸入歷史 din_pipe` | `sort_inst` | sort_din、tuser_pipe | `sort_din`、`tuser_pipe` |
| `設定 RAM` | `sort_inst` | sort_sel | `sort_sel` |

</details>

<details markdown="1"><summary>埠（22）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_sclk` | 輸入 | 1 |
| `i_srst` | 輸入 | 1 |
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `ram_wr` | 輸入 | 1 |
| `ram_addr` | 輸入 | `[15:0]` |
| `ram_wr_data` | 輸入 | `[RAM_D_WIDTH-1:0]` |
| `vp_is_empty` | 輸出 | `[VP_COUNT-1:0]` |
| `vp_almost_full` | 輸出 | `[VP_COUNT-1:0]` |
| `din` | 輸入 | `[DIN_WIDTH-1:0]` |
| `din_valid` | 輸入 | 1 |
| `din_tuser` | 輸入 | `[W_USER-1:0]` |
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

被誰使用：[`packetizer_top`](README.md)（`packetizer_inst`）
