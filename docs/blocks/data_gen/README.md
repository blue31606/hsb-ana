# `data_gen`

位置：[`HOLOLINK_top`](../README.md) › **`data_gen`**（`u_sen_rx_data_gen`）

## 功能綜觀

每個 sensor RX 一份的測試資料產生器（定義 `SIF_RX_DATA_GEN` 時存在）。

依暫存器設定產生 PRBS 或遞增資料，可與 PPS 同步開始；暫存器選擇後取代感測器輸入送進 `packetizer_top`，用來在沒有感測器時測試資料路徑。

原始碼：[`fpga/nv_hsb_ip/data_gen/data_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv)（317 行）。分類：測試・資料產生。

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
| 本層邏輯「本層邏輯」 | — | 測試資料產生器的狀態機（`i_sif_clk`）。 |

### `u_s_data_gen_apb_reg`（s_apb_reg）

資料產生器的 APB 暫存器：模式、長度、致能，以及 `o_data_gen_axis_mux`（是否以產生器取代感測器輸入）。

- 輸入來自：埠 `APB`（APB）；本層邏輯「本層邏輯」（stat_reg）
- 輸出送往：`u_axis_buffer`（axis_tdata、axis_tvalid）；本模組的輸出埠（o_data_gen_axis_mux）
- 參數：`N_CTRL = sen_rx_data_gen_nctrl`、`N_STAT = sen_rx_data_gen_nstat`、`W_OFST = w_ofst`、`R_CTRL = 48`
- 原始碼：[L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L100-L105)

### `u_prbs_lfsr_hc`（prbs_lfsr_hc）

PRBS 產生器：每拍依目前狀態算出下一組 `DATA_WIDTH` 位元的偽隨機資料。

- 輸入來自：本層邏輯「本層邏輯」（crc）
- 輸出送往：本層邏輯「本層邏輯」（crc_next）
- 參數：`DATA_WIDTH = GEN_DWIDTH`
- 原始碼：[L234](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L234-L236)

### `u_axis_buffer`（axis_buffer）

產生的資料先存入緩衝，再以 AXIS 輸出到 `o_axis_*`。

- 輸入來自：`u_s_data_gen_apb_reg`（axis_tdata、axis_tvalid）；本層邏輯「本層邏輯」（axis_*）
- 輸出送往：埠 `o_axis_*`（o_axis_*）
- 參數：`IN_DWIDTH = W_DATA`、`OUT_DWIDTH = W_DATA`、`WAIT2SEND = 0`、`BUF_DEPTH = 16`、`DUAL_CLOCK = 0`、`OUTPUT_SKID = '0`
- 原始碼：[L286](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L286-L293)

### 本層邏輯「本層邏輯」

測試資料產生器的狀態機（`i_sif_clk`）。IDLE：在 PPS 同步模式下等 `pps` 且已致能才開始，否則等致能位元的上升沿。GEN_DATA：用 `output_div_cnt` 累加 `output_div` 做速率分頻——累加器最高位翻轉（`div_msb != div_msb_r`）時才送一拍（`output_ena`），每送一拍 `data_gen_counter` 加 `W_KEEP` byte；計數達 `data_gen_size` 且非連續模式時送 `tlast` 進 DONE；致能被關掉時也立即送 `tlast` 收尾。DONE 等下游接受後回 IDLE。PRBS 模式下 `crc`（31 bit LFSR，種子 `prbs_seed`，在致能上升沿載入）每送一拍前進一次，輸出取 `crc_next` 的反相當資料；`tkeep` 在送資料時全 1，`tuser` 固定 0。

- 輸入來自：`u_prbs_lfsr_hc`（crc_next）；本模組的輸入埠（i_pps）
- 輸出送往：`u_axis_buffer`（axis_*）；`u_prbs_lfsr_hc`（crc）；`u_s_data_gen_apb_reg`（stat_reg）
- 詳細說明：[本層邏輯](data_gen-logic.md)

## 運作細節

| 模組 | 原始碼 | 用途 | 使用位置 |
|---|---|---|---|
| `data_gen` | [`data_gen/data_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv)（316 行） | 在 SIF RX 前產生 PRBS 或遞增計數資料，取代感測器輸入 | `HOLOLINK_top`（`SIF_RX_DATA_GEN` 定義時，[L1380](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1380)） |
| `prbs_lfsr_hc` | [`data_gen/prbs_lfsr_hc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/prbs_lfsr_hc.sv) | 展開的 PRBS-31 LFSR | `data_gen` |

### `data_gen`

#### 介面

| 方向 | 名稱 | 說明 |
|---|---|---|
| out | `o_axis_*` | SIF 時脈，`W_DATA` 寬 |
| out | `o_data_gen_axis_mux` | = `data_gen_ena`。`HOLOLINK_top` 用它在感測器輸入與測試資料之間切換，並把感測器端 `tready` 綁 0 |
| in | `i_pps` | `HOLOLINK_top` 綁 0 |

#### 行為

狀態機 `IDLE → GEN_DATA → DONE`：

1. `data_gen_ena` 上升緣進入 `GEN_DATA`。
2. 速率控制：`output_div_cnt += output_rate`，bit 16（模擬時 bit 4）每次翻轉（0→1 或 1→0）就輸出一拍，bit 16 每累加 2¹⁶ 翻轉一次，所以輸出速率 ≈ `output_rate / 2^16` 拍/時脈，`output_rate` 接近 `0xFFFF` 時約每拍輸出。
3. 非連續模式：累計輸出 `data_gen_size` byte 後送 `tlast`，回到 `IDLE`。連續模式（`ena[1]`）：持續輸出直到 `data_gen_ena` 清 0。
4. 資料：
   - PRBS（`mode = 0`）：16-bit PRBS（seed 取 `prbs_seed[30:0]`），整個匯流排由同一個值加上段落 index 組成（`prbs + k`）。
   - 計數（`mode = 1`）：每 16-bit 一個遞增值。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `SIMULATION`：[L72–L76](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L72-L76)
- `else`：未定義 SIMULATION：[L76–L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L76-L80)

設定值：

- `SIMULATION`：各板級都未定義

## 暫存器

[暫存器位址與欄位](data_gen-regs.md)：`u_s_data_gen_apb_reg`，共 7 個暫存器。

## 參考

<details markdown="1"><summary>參數（2）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `512` |  |
| `W_KEEP` | `W_DATA/8` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_sen_rx_data_gen`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1382) | `W_DATA = SIF_RX_WIDTH[i]` |

</details>

<details markdown="1"><summary>連線明細（9）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_prbs_lfsr_hc` | `本層邏輯` | crc_next | `crc_next` |
| `u_s_data_gen_apb_reg` | `u_axis_buffer` | axis_tdata、axis_tvalid | `axis_tdata`、`axis_tvalid` |
| `u_s_data_gen_apb_reg` | `其他（輸出）` | o_data_gen_axis_mux | `o_data_gen_axis_mux` |
| `APB（輸入）` | `u_s_data_gen_apb_reg` | APB | `i_apb_m2s` |
| `其他（輸入）` | `本層邏輯` | i_pps | `i_pps` |
| `u_axis_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `本層邏輯` | `u_axis_buffer` | axis_* | `axis_tkeep`、`axis_tlast`、`axis_tuser` |
| `本層邏輯` | `u_prbs_lfsr_hc` | crc | `crc` |
| `本層邏輯` | `u_s_data_gen_apb_reg` | stat_reg | `stat_reg` |

</details>

<details markdown="1"><summary>埠（14）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_apb_clk` | 輸入 | 1 |
| `i_apb_rst` | 輸入 | 1 |
| `i_sif_clk` | 輸入 | 1 |
| `i_sif_rst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_pps` | 輸入 | 1 |
| `o_data_gen_axis_mux` | 輸出 | 1 |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[W_DATA-1:0]` |
| `o_axis_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `o_axis_tuser` | 輸出 | 1 |
| `o_axis_tlast` | 輸出 | 1 |
| `i_axis_tready` | 輸入 | 1 |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`u_sen_rx_data_gen`）
