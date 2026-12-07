# `ptp_egress`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_egress`**（`u_ptp_egress`）

## 功能綜觀

**PTP 送出路徑，位於 `ptp_top` 內。** 把 `ptp_dly` 給的 PTP 訊息向量依訊息長度轉成 AXIS 封包輸出。

## 方塊圖

[![ptp_egress block view](ptp_egress.svg)](ptp_egress.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

### `req_to_axis`（[`vec_to_axis_dyn_len`](../lib/vec_to_axis_dyn_len.md)）

**把 PTP 訊息向量轉成 AXIS 拍，長度依訊息類型（`o_ptp_tx_len`）而定。**

### 本層邏輯：本層邏輯

**PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0），下游的 `tready` 回接給內部，`o_ptp_egress_busy` 取自封包產生器的 busy。** 實際組封包的邏輯在 `vec_to_axis` 子模組裡。

## 相關

被誰使用：[`ptp_top`](README.md)（`u_ptp_egress`）
