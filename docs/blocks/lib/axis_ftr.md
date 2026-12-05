# `axis_ftr`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › **`axis_ftr`**（`axis_append_ftr`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_ftr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv)（186 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_ftr block view](axis_ftr.svg)](axis_ftr.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](axis_ftr-logic.md) | 決定要附加在封包尾端的 footer 位元組怎麼對齊。 |

## 運作

決定要附加在封包尾端的 footer 位元組怎麼對齊。最後一個 beat（`tlast`）且 `i_ftr_en` 時，footer 依該 beat 已用的 byte 數 `idx` 左移 `idx×8` bit，接在資料後面；若同一 beat 放不下，狀態機進 `APPEND_FTR`，下一拍再把剩下的部分右移 `r_idx×8` bit 送出（多出一個 beat）。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `FTR_WIDTH` | `32` |  |
| `DWIDTH` | `64` |  |
| `W_KEEP` | `DWIDTH/8` |  |
| `W_USER` | `1` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`roce_icrc`](roce_icrc.md) | [`axis_append_ftr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L344) | `FTR_WIDTH = 32`、`DWIDTH = W_DATA`、`W_USER = W_USER` |

## 埠

<details><summary>17 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_ftr` | 輸入 | `[FTR_WIDTH-1:0]` |
| `i_ftr_val` | 輸入 | 1 |
| `i_ftr_en` | 輸入 | 1 |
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

## 被誰使用

- [`roce_icrc`](roce_icrc.md)：`axis_append_ftr`
