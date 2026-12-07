# `axis_hdr`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › **`axis_hdr`**（`u_axis_hdr`）

## 功能綜觀

在封包 payload 前面加上 header：第一拍時鎖存 header，依 header 與資料寬度的關係把 header 與 payload 拼接成連續的資料拍。

## 方塊圖

[![axis_hdr block view](axis_hdr.svg)](axis_hdr.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_reg` | [`axis_reg`](axis_reg.md) | 輸出暫存級：header 與 payload 拼接後的資料打一拍輸出。 |
| 本層邏輯：本層邏輯 | — | 在封包前面插入 header 的控制。 |

### `u_axis_reg`（axis_reg）

輸出暫存級：header 與 payload 拼接後的資料打一拍輸出。

### 本層邏輯：本層邏輯

在封包前面插入 header 的控制。封包第一拍（`i_axis_rx_tvalid && !is_packet`）時把 `i_hdr` 鎖進 `hdr`，並把 `is_packet` 設起來直到該包的 `tlast` 被接受；`r_axis_tuser` 在 FSM 啟動時取第一拍的 `tuser`。`append_state` 在下游 ready 時前進，`cnt` 計算目前送到 header 的第幾拍（回 IDLE 時清 0）。因為 header 讓資料往後錯位，原封包的 `tlast` 可能落在多出來的一拍：在非 HDR / IDLE 狀態看到輸入 `tlast` 就設 `tlast_flag`，並把錯位後的最後一拍 `tkeep`（`tkeep_final` 的上半）存在 `r_tkeep`，供多出的尾拍使用。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `DWIDTH` / `HDR_DATA_BITS` / `HDR_WIDTH`

| 條件 | header 與資料的拼接 |
|---|---|
| `HDR_WIDTH < DWIDTH` | header 與第一段資料在同一拍：`{資料低位, header}`。 |
| `HDR_DATA_BITS != DWIDTH`（header 多拍且最後一拍未滿） | 前幾拍純 header，最後一拍 `{資料低位, header 剩餘}`，之後資料需錯位拼接。 |
| `HDR_DATA_BITS == DWIDTH` | header 最後一拍剛好填滿，下一拍起資料不需錯位（`APPEND_DATA_EVEN`）。 |

只改變本模組自己邏輯的條件：`HDR_WIDTH < DWIDTH`、`HDR_DATA_BITS != DWIDTH`、以上條件都不成立（`else`）。

設定值：

- `DWIDTH` 預設 `64`
- `rx_ls_parser` 的 `u_axis_hdr` 傳入 `AXI_LS_DWIDTH`
- `HDR_WIDTH` 預設 `224`
- `rx_ls_parser` 的 `u_axis_hdr` 傳入 `336`

## 相關

被誰使用：[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_axis_hdr`）
