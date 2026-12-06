# `dp_pkt`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **`dp_pkt`**（`dp_data_inst`）

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv)（262 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![dp_pkt block view](dp_pkt.svg)](dp_pkt.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](dp_pkt-logic.md) | dp_pkt 的封包長度控制與 CRC 接力。 |

## 運作

dp_pkt 的封包長度控制與 CRC 接力。(1) 每次 `i_pkt_len_en`（header FSM 決定好要送哪個 VP、送多長）時鎖存授權輸入 `gnt_idx` 與 `pkt_len`，`pkt_active` 拉起，開始從該輸入搬資料；`pkt_cnt` 每拍加一，數到 `pkt_len` 就結束這個封包。(2) 來源資料比預定長度早結束（輸入 `tlast` 先到）時，剩下的拍數用 padding 補滿（`pkt_pad`，不再對上游 ready），並記下 `sif_tlast` 給上層、`unsync` 與補了幾拍（`unsync_cnt`），表示這個 frame 與封包邊界沒對齊。(3) CRC 是跨封包接力計算的：開始一個封包時先載入上次存下的該 VP CRC（`i_crc`，`crc_ld` 延遲兩拍等索引就緒），之後每個非 padding 的有效 beat 用 `frame_crc_inst` 前進；`o_crc` / `o_crc_idx` / `o_crc_valid` 把結果寫回該 VP 的狀態，供下一個封包接續。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `64` |  |
| `W_KEEP` | `8` |  |
| `N_INPT` | `4` |  |
| `W_INPT` | `$clog2(N_INPT) + 1` |  |
| `MTU` | `1500` |  |
| `W_CNT` | `$clog2(MTU)+1` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `WIDE_DATA`

`WIDE_DATA = 1` 時封包長度換算 page 數不進位；`0` 時長度低位不為 0 就多算一個 page。

只有宣告、assign 或 always 的分支：

- `WIDE_DATA`：[L187–L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L187-L189)
- 以上條件都不成立（`else`）：[L189–L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L189-L191)

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt_top`](README.md) | [`dp_data_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L159) | `W_DATA = W_DATA`、`W_KEEP = W_KEEP`、`N_INPT = N_INPT`、`MTU = MTU` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `frame_crc_inst` | [`lfsr_hc`](../lib/lfsr_hc.md) |  | [L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L218-L220) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `frame_crc_inst` | `本層邏輯` | crc_out | `crc_out` |
| `i_axis_*（輸入）` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata` |
| `i_axis_*（輸入）` | `本層邏輯` | i_axis_* | `i_axis_tlast` |
| `其他（輸入）` | `本層邏輯` | i_tlast_done_*<br/>＋i_crc 等 4 條 | `i_crc`、`i_gnt_idx`、`i_pkt_len`、`i_pkt_len_en`、`i_tlast_done` |
| `本層邏輯` | `frame_crc_inst` | crc_axis_*<br/>＋crc_in | `crc_axis_tdata`、`crc_in` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `本層邏輯` | `其他（輸出）` | o_crc 等 6 條 | `o_crc`、`o_crc_idx`、`o_crc_valid`、`o_hif_not_busy_soon`、`o_unsync`、`o_unsync_cnt` |
| `本層邏輯` | `o_*（輸出）` | o_* | `o_tlast` |

</details>

## 埠

<details><summary>25 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_pkt_len` | 輸入 | `[W_CNT-1:0]` |
| `i_pkt_len_en` | 輸入 | 1 |
| `i_gnt_idx` | 輸入 | `[W_INPT-1:0]` |
| `o_tlast` | 輸出 | `[N_INPT-1:0]` |
| `i_tlast_done` | 輸入 | 1 |
| `o_unsync` | 輸出 | 1 |
| `o_unsync_cnt` | 輸出 | `[W_CNT-1:0]` |
| `i_crc` | 輸入 | `[31:0]` |
| `o_crc` | 輸出 | `[31:0]` |
| `o_crc_idx` | 輸出 | `[$clog2(N_INPT):0]` |
| `o_crc_valid` | 輸出 | 1 |
| `i_axis_tvalid` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tlast` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tdata` | 輸入 | `[W_DATA-1:0]` |
| `i_axis_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `i_axis_tuser` | 輸入 | `[N_INPT-1:0]` |
| `o_axis_tready` | 輸出 | `[N_INPT-1:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[W_DATA-1:0]` |
| `o_axis_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `i_axis_tready` | 輸入 | 1 |
| `o_hif_not_busy_soon` | 輸出 | 1 |

</details>

## 被誰使用

- [`dp_pkt_top`](README.md)：`dp_data_inst`
