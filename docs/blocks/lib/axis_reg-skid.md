# `axis_reg`：skid

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_reg`](axis_reg.md) › **skid**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`axis_reg`](axis_reg.md)。

## 概要

一級 AXIS 暫存。`SKID = 1`（預設）時有兩格：輸出暫存 `r` 卡住時，上游在同一拍已經送出的 beat 由 `sr` 接住，`tready` 下一拍才降下來，所以 `tready` 也是暫存器輸出，下游的 ready 不會一路組合傳到上游；`r` 送出時從 `sr` 補回，輸出沒有空拍。`SKID = 0` 時只有一格，`tready` 直接由下游 ready 組合而成。

## 重點

- `tdata` / `tvalid` 與 `tready` 都由暫存器輸出（`SKID = 1`）。
- 輸出暫存器 `r` 不能載入時，上游送來的一拍存進 `sr`，`skid` 設為 1。
- `o_axis_rx_tready = r_axis_ready`，其值恆等於 `!skid`。
- `load` 成立時先把 `sr` 搬進 `r`，再接收上游。

## 圖

[![skid](axis_reg-skid.svg)](axis_reg-skid.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 逐拍：下游突然不 ready 時

| 拍 | 上游送 | 下游 ready | `r`（輸出） | `sr`（skid） | 對上游的 ready |
|---|---|---|---|---|---|
| 0 | A | 1 | A | — | 1 |
| 1 | B | **0** | A（沒被取走，保持） | **B（接住）** | 1 → 下一拍變 0 |
| 2 | C（上游看到 ready = 0，保持 C） | 0 | A | B | 0 |
| 3 | C | 1 | **B**（從 skid 補） | — | 1 |
| 4 | D | 1 | C | — | 1 |

第 1 拍下游 ready 為 0 時，上游在同一拍送出的 B 存進 `sr`；對上游的 ready 在下一拍變 0。

`SKID = 0`：只有 `r` 一格，`o_axis_rx_tready = !r_valid || 下游 ready`，ready 是組合路徑，時序較差但少一組暫存器。
