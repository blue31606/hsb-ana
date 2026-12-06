# `data_gen`

位置：[`HOLOLINK_top`](../README.md) › **`data_gen`**（`u_sen_rx_data_gen`）

原始碼：[`fpga/nv_hsb_ip/data_gen/data_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv)（317 行）。分類：測試・資料產生。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![data_gen block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](data_gen-logic.md) | 測試資料產生器的狀態機（`i_sif_clk`）。 |
| [暫存器](data_gen-regs.md) | `u_s_data_gen_apb_reg` 的位址與用途；總表 7 個暫存器 |

## 說明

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

#### 暫存器

基底 `0x0100_0100 + SIF × 0x1_0000`。

| Offset | 名稱 | 說明 |
|---|---|---|
| 0x04 | `sen_rx_data_gen_ena` | `[0]` 啟用、`[1]` 連續模式 |
| 0x08 | `sen_rx_data_gen_mode` | `[1:0]` 0 = PRBS、1 = 計數 |
| 0x0C | `sen_rx_data_gen_size` | 每個 frame 的 byte 數 |
| 0x10 | `sen_rx_data_gen_output_rate` | `[15:0]` 速率 |
| 0x14 | `sen_rx_data_gen_pps_sync` | 程式碼中被註解掉（`pps_sync_mode = 0`） |
| 0x24 | `sen_rx_prbs_seed` | PRBS 初值 |

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `512` |  |
| `W_KEEP` | `W_DATA/8` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `SIMULATION`：[L72–L76](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L72-L76)
- `else`：未定義 SIMULATION：[L76–L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L76-L80)

設定值：

- `SIMULATION`：各板級都未定義

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_sen_rx_data_gen`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1382) | `W_DATA = SIF_RX_WIDTH[i]` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_s_data_gen_apb_reg` | [`s_apb_reg`](../lib/s_apb_reg.md) |  | [L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L100-L105) |
| `u_prbs_lfsr_hc` | [`prbs_lfsr_hc`](prbs_lfsr_hc.md) |  | [L234](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L234-L236) |
| `u_axis_buffer` | [`axis_buffer`](../lib/axis_buffer.md) |  | [L286](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L286-L293) |

<details><summary>連線明細</summary>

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

## 埠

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

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_sen_rx_data_gen`
