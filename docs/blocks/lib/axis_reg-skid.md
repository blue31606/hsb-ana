# `axis_reg`：skid

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_reg`](axis_reg.md) › **skid**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`axis_reg`](axis_reg.md)。

## 概要

一級 AXIS 暫存。`SKID = 1`（預設）時有兩格：輸出暫存 `r` 卡住時，上游在同一拍已經送出的 beat 由 `sr` 接住，`tready` 下一拍才降下來，所以 `tready` 也是暫存器輸出，下游的 ready 不會一路組合傳到上游；`r` 送出時從 `sr` 補回，輸出沒有空拍。`SKID = 0` 時只有一格，`tready` 直接由下游 ready 組合而成。

## 重點

- **目的**：切斷 `tdata` / `tvalid` 與反方向 `tready` 的組合路徑，又不降低吞吐量。
- **為什麼要第二格**：`tready` 打一拍後，下游剛停的那一拍上游已經送出資料，需要 `sr` 接住，否則會丟。
- **`tready` = `!skid`**：只看 skid 格有沒有被佔用，與下游這拍的 ready 無關，所以是暫存器輸出。
- **下游恢復時沒有空拍**：先從 `sr` 補，再接上游。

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

重點：第 1 拍下游剛掉 ready 時，上游已經在同一拍送出了 B——如果沒有 skid，B 就會遺失，除非把下游 ready 組合地直接接回上游。skid 讓 ready 晚一拍才降，代價是多一格暫存。

`SKID = 0`：只有 `r` 一格，`o_axis_rx_tready = !r_valid || 下游 ready`，ready 是組合路徑，時序較差但少一組暫存器。
