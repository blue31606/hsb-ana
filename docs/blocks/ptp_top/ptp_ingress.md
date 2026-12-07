# `ptp_ingress`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_ingress`**（`u_ptp_ingress`）

## 功能綜觀

**PTP 收進路徑，位於 `ptp_top` 內。** 去掉 PTP 封包的 Ethernet / IP / UDP header，把 PTP 訊息從 HIF 時脈搬到 PTP 時脈，收集成一個向量並按 byte 拆開給 `ptp_parser`。

## 方塊圖

[![ptp_ingress block view](ptp_ingress.svg)](ptp_ingress.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

### `ptp_axis_drop`（[`axis_drop`](../lib/axis_drop.md)）

**去掉 PTP 封包前面的 Ethernet / IP / UDP header。**

### `u_axis_buffer`（[`axis_buffer`](../lib/axis_buffer.md)）

**PTP 訊息的緩衝，並從 HIF 時脈跨到 PTP 時脈。**

### `ptp_axis_reg`（[`axis_reg`](../lib/axis_reg.md)）

**緩衝輸出的暫存級。**

### `axis_to_ptp`（[`axis_to_vec`](../lib/axis_to_vec.md)）

**把 PTP 訊息收集成一個向量（`o_ptp_ingress_data`），完成時 `o_ptp_ingress_vld` 拉高。**

### 本層邏輯：本層邏輯

**PTP 收進路徑：`axis_to_ptp` 把收到的 PTP 封包收成一個寬向量 `ptp_ingress_data`，這裡把它按 byte 拆成陣列 `o_ptp_ingress_data` 給後續解析。**

- `ptp_done` 固定為 1，表示使用端隨時可接收，向量不會卡住。
- 每收到一個 PTP 訊息（`ptp_ingress_vld`）時把該封包的 `tuser`（時間戳相關旗標）鎖存，輸出成 `o_inp_axis_tuser`。

## 相關

被誰使用：[`ptp_top`](README.md)（`u_ptp_ingress`）
