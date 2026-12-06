# `priority_arb`：grant 規則

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › [`priority_arb`](priority_arb.md) › **grant 規則**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`priority_arb`](priority_arb.md)。

## 概要

與 `rrarb` 同樣的 lock 規則，挑新的時取 index 最小的 req。

## 重點

- **鎖定規則與 rrarb 相同**：持有者還在請求就不換，不 idle 就不給新的。
- **挑新的時永遠取 index 最小的**：適合本來就有優先順序的場合，但低優先的可能等很久。

## 圖

[![grant 規則](priority_arb-grant.svg)](priority_arb-grant.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 與 rrarb 的差別

鎖定規則相同（持有者還在請求就不換；不 idle 就不給新的）。差別只在挑新的那一刻：priority_arb 一律挑 **index 最小** 的請求，沒有指標。
結果是 index 小的來源永遠優先，大的可能被餓死——適合優先權本來就有高低的地方，例如 `dp_pkt_ts` 的時間戳寫入、`ctrl_bus_evt_fsm` 的事件服務順序（事件 0 最優先）。
