# `dp_pkt_hdr`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **`dp_pkt_hdr`**（`hdr_formation`）

## 功能綜觀

封包 header 的產生器，位於 `dp_pkt_top` 內。依 header 類型（RoCE、CoE 等）選擇 header 內容與長度，在 payload 之前以 AXIS 送出；送出期間 `o_busy` 為 1。

## 方塊圖

[![dp_pkt_hdr block view](dp_pkt_hdr.svg)](dp_pkt_hdr.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_reg` | [`axis_reg`](../lib/axis_reg.md) | header 輸出的暫存級。 |
| 本層邏輯：本層邏輯 | — | 把封包 header 以 AXI-Stream 送出（header 在資料之前）。 |

### `u_axis_reg`（axis_reg）

header 輸出的暫存級。

### 本層邏輯：本層邏輯

把封包 header 以 AXI-Stream 送出（header 在資料之前）。依 `i_header_type` 選擇 header 內容與長度：`000` RoCE header；`?01` CoE header；`010` metadata + 立即值（`i_wr_imm`）+ RoCE header；`?11` metadata + CoE header；`100` 立即值 + RoCE header（WRITE with IMM）。每種型式有固定的拍數（`HDR_xx_CYCLES`）與最後一拍 `tkeep`（`HDR_xx_TKEEP`）。`i_trigger` 上升沿啟動：AXI_SEND 每拍送 `hdr` 的第 `cnt` 段，下游 ready 才前進，`is_last` 依型式判斷倒數第二拍以便下一拍拉 `tlast`；AXI_LAST 送完回 IDLE。`tuser` 在觸發時取 `i_tuser`，整個 header 期間保持。

## 相關

被誰使用：[`dp_pkt_top`](README.md)（`hdr_formation`）
