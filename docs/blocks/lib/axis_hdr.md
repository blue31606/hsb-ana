# `axis_hdr`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › **`axis_hdr`**（`u_axis_hdr`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_hdr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv)（264 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_hdr block view](axis_hdr.svg)](axis_hdr.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](axis_hdr-logic.md) | 在封包前面插入 header 的控制。 |

## 運作

在封包前面插入 header 的控制。封包第一拍（`i_axis_rx_tvalid && !is_packet`）時把 `i_hdr` 鎖進 `hdr`，並把 `is_packet` 設起來直到該包的 `tlast` 被接受；`r_axis_tuser` 在 FSM 啟動時取第一拍的 `tuser`。`append_state` 在下游 ready 時前進，`cnt` 計算目前送到 header 的第幾拍（回 IDLE 時清 0）。因為 header 讓資料往後錯位，原封包的 `tlast` 可能落在多出來的一拍：在非 HDR / IDLE 狀態看到輸入 `tlast` 就設 `tlast_flag`，並把錯位後的最後一拍 `tkeep`（`tkeep_final` 的上半）存在 `r_tkeep`，供多出的尾拍使用。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `HDR_WIDTH` | `224` |  |
| `DWIDTH` | `64` |  |
| `W_USER` | `1` |  |
| `W_KEEP` | `DWIDTH/8` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `DWIDTH` / `HDR_DATA_BITS` / `HDR_WIDTH`

| 條件 | header 與資料的拼接 |
|---|---|
| `HDR_WIDTH < DWIDTH` | header 與第一段資料在同一拍：`{資料低位, header}`。 |
| `HDR_DATA_BITS != DWIDTH`（header 多拍且最後一拍未滿） | 前幾拍純 header，最後一拍 `{資料低位, header 剩餘}`，之後資料需錯位拼接。 |
| `HDR_DATA_BITS == DWIDTH` | header 最後一拍剛好填滿，下一拍起資料不需錯位（`APPEND_DATA_EVEN`）。 |

只有宣告、assign 或 always 的分支：

- `HDR_WIDTH < DWIDTH`：[L102–L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L102-L109)
- `HDR_DATA_BITS != DWIDTH`：[L110–L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L110-L118)
- 以上條件都不成立（`else`）：[L119–L125](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L119-L125)

設定值：

- `DWIDTH` 預設 `64`
- `rx_ls_parser` 的 `u_axis_hdr` 傳入 `AXI_LS_DWIDTH`
- `HDR_WIDTH` 預設 `224`
- `rx_ls_parser` 的 `u_axis_hdr` 傳入 `336`

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_ls_parser`](../rx_ls_parser/README.md) | [`u_axis_hdr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L532) | `HDR_WIDTH = 336`、`DWIDTH = AXI_LS_DWIDTH`、`W_USER = W_NUM_HOST + 1 + AXI_UWIDTH` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_axis_reg` | [`axis_reg`](axis_reg.md) |  | [L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L249-L251) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i_axis_rx_*（輸入）` | `u_axis_reg` | hdr_axis_* | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid` |
| `其他（輸入）` | `本層邏輯` | i_hdr | `i_hdr` |
| `其他（輸入）` | `u_axis_reg` | hdr_axis_tdata 等 5 條 | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid` |
| `u_axis_reg` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_hdr` | 輸入 | `[HDR_WIDTH-1:0]` |
| `i_hdr_en` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_rx_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

## 被誰使用

- [`rx_ls_parser`](../rx_ls_parser/README.md)：`u_axis_hdr`
