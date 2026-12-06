# `rrarb`：grant 規則

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › [`rrarb`](rrarb.md) › **grant 規則**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`rrarb`](rrarb.md)。

## 概要

上一拍的持有者 req 還在就繼續給它；不在且 `idle` 時才挑新的：round-robin 從 `ptr` 起找第一個 req（8 個一組分層搜尋），`ptr` 移到這次 grant 的下一個。何時算 `idle` 由使用端決定。

## 重點

- 上一拍的得主仍在請求時維持 grant（`gnt_d1`）。
- `idle` 為 1 時才挑新的得主；`idle` 由使用端接線決定。
- 挑新的得主時從 `ptr`（上次得主的下一個）開始找第一個請求。

## 圖

[![grant 規則](rrarb-grant.svg)](rrarb-grant.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 舉例（4 個請求者，round-robin）

| 拍 | req | 上一拍 gnt | idle | 這拍 gnt | 原因 | ptr 之後 |
|---|---|---|---|---|---|---|
| 0 | 0110 | 0000 | 1 | 0010（1） | 從 ptr = 0 開始找，第一個是 1 | 2 |
| 1 | 0110 | 0010 | 0 | 0010 | 持有者 1 還在請求 → 鎖住 | 2 |
| 2 | 0100 | 0010 | 0 | 0000 | 持有者放手，但不是 idle → 先不給 | 2 |
| 3 | 0101 | 0000 | 1 | 0100（2） | idle，從 ptr = 2 找 | 3 |
| 4 | 0001 | 0100 | 1 | 0001（0） | 2 放手且 idle，從 3 找，繞回 0 | 1 |

`idle` 通常接「目前沒有封包在傳」（`axis_arb` 的 `!pkt_active`），所以授權以封包為單位輪流。`STICKY_EN` 時 idle 為 0 就一直鎖住。請求數多時分組搜尋（每組 `GROUP_SIZE` 個）以縮短組合路徑，結果與攤平搜尋相同。
