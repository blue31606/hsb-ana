# `axis_hdr`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › **`axis_hdr`**（`u_axis_hdr`）

## 功能綜觀

在封包 payload 前面加上 header：第一拍時鎖存 header，依 header 與資料寬度的關係把 header 與 payload 拼接成連續的資料拍。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_hdr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv)（264 行）。分類：資料路徑・緩衝。

## 方塊圖

[![axis_hdr block view](axis_hdr.svg)](axis_hdr.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_reg` | [`axis_reg`](axis_reg.md) | 輸出暫存級：header 與 payload 拼接後的資料打一拍輸出。 |
| 本層邏輯「本層邏輯」 | — | 在封包前面插入 header 的控制。 |

### `u_axis_reg`（axis_reg）

輸出暫存級：header 與 payload 拼接後的資料打一拍輸出。

- 輸入來自：埠 `i_axis_rx_*`（hdr_axis_*）；本模組的輸入埠（hdr_axis_tdata 等 5 條）
- 輸出送往：埠 `o_axis_tx_*`（o_axis_tx_*）
- 參數：`DWIDTH = DWIDTH + W_KEEP + W_USER + 1`
- 原始碼：[L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L249-L251)

### 本層邏輯「本層邏輯」

在封包前面插入 header 的控制。封包第一拍（`i_axis_rx_tvalid && !is_packet`）時把 `i_hdr` 鎖進 `hdr`，並把 `is_packet` 設起來直到該包的 `tlast` 被接受；`r_axis_tuser` 在 FSM 啟動時取第一拍的 `tuser`。`append_state` 在下游 ready 時前進，`cnt` 計算目前送到 header 的第幾拍（回 IDLE 時清 0）。因為 header 讓資料往後錯位，原封包的 `tlast` 可能落在多出來的一拍：在非 HDR / IDLE 狀態看到輸入 `tlast` 就設 `tlast_flag`，並把錯位後的最後一拍 `tkeep`（`tkeep_final` 的上半）存在 `r_tkeep`，供多出的尾拍使用。

- 輸入來自：本模組的輸入埠（i_hdr）
- 詳細說明：[本層邏輯](axis_hdr-logic.md)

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

## 參考

<details markdown="1"><summary>參數（4）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `HDR_WIDTH` | `224` |  |
| `DWIDTH` | `64` |  |
| `W_USER` | `1` |  |
| `W_KEEP` | `DWIDTH/8` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_ls_parser`](../rx_ls_parser/README.md) | [`u_axis_hdr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L532) | `HDR_WIDTH = 336`、`DWIDTH = AXI_LS_DWIDTH`、`W_USER = W_NUM_HOST + 1 + AXI_UWIDTH` |

</details>

<details markdown="1"><summary>連線明細（4）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i_axis_rx_*（輸入）` | `u_axis_reg` | hdr_axis_* | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid` |
| `其他（輸入）` | `本層邏輯` | i_hdr | `i_hdr` |
| `其他（輸入）` | `u_axis_reg` | hdr_axis_tdata 等 5 條 | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid` |
| `u_axis_reg` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |

</details>

<details markdown="1"><summary>埠（16）</summary>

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

</details>

被誰使用：[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_axis_hdr`）
