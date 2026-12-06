# `ptp_timer`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_timer`**（`u_ptp_timer`）

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_timer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv)（208 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![ptp_timer block view](ptp_timer.svg)](ptp_timer.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](ptp_timer-logic.md) | PTP 本地時鐘：`{sec, nano_sec}`，奈秒帶 `W_FRAC_NS` 位小數。 |

## 運作

PTP 本地時鐘：`{sec, nano_sec}`，奈秒帶 `W_FRAC_NS` 位小數。每拍加上增量 `inc`（標稱值加 DPLL 的頻率調整 `i_fa_adj`），所以頻率可以微調。提前一拍算好「加兩次增量」的 `nano_sec_2inc_r`，並比較是否超過 10^9（`nano_sec_gt_bil`）：超過時秒數加一、奈秒減 10^9（小數保留），同時輸出一拍 `o_pps`。`i_sync_ts_vld` 時直接把時間設成 `i_sync_ts`（粗同步：秒與奈秒，小數清 0）。`o_dly_asymm_ns` 是累積的非對稱延遲修正取整數奈秒部分。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `HIF_CLK_FREQ` | `156250000` | clock period in Hz |
| `PTP_CLK_FREQ` | `10000000` |  |
| `AXI_DWIDTH` | `64` |  |
| `W_DLY` | `32` |  |
| `W_FA` | `32` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `SIMULATION`：[L58–L60](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L58-L60)
- `else`：未定義 SIMULATION：[L60–L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L60-L62)

設定值：

- `SIMULATION`：各板級都未定義

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_top`](README.md) | [`u_ptp_timer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L351) | `HIF_CLK_FREQ = HIF_CLK_FREQ`、`PTP_CLK_FREQ = PTP_CLK_FREQ`、`AXI_DWIDTH = AXI_DWIDTH`、`W_DLY = W_DLY`、`W_FA = W_FA` |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_enable` | 輸入 | 1 |
| `i_sync_ts` | 輸入 | `[79:0]` |
| `i_sync_ts_vld` | 輸入 | 1 |
| `i_fa_adj` | 輸入 | `[W_FA-1:0]` |
| `i_fa_adj_vld` | 輸入 | 1 |
| `o_pps` | 輸出 | 1 |
| `o_sec` | 輸出 | `[47:0]` |
| `o_nano_sec` | 輸出 | `[31:0]` |
| `o_frac_nano_sec` | 輸出 | `[47:0]` |
| `o_inc` | 輸出 | `[47:0]` |
| `o_dly_asymm_ns` | 輸出 | `[W_DLY-1:0]` |

## 被誰使用

- [`ptp_top`](README.md)：`u_ptp_timer`
