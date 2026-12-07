# `priority_arb`：授權規則

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › [`priority_arb`](priority_arb.md) › **授權規則**

## 概要

與 `rrarb` 同樣的 lock 規則，挑新的時取 index 最小的 req。

## 重點

- **鎖定規則與 `rrarb` 相同**：得主仍在請求時維持，不 idle 時不給新的。
- 挑新的得主時取 index 最小的請求。

## 圖

[![授權規則](priority_arb-grant.svg)](priority_arb-grant.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 與 rrarb 的差別

鎖定規則相同（持有者還在請求就不換；不 idle 就不給新的）。差別只在挑新的那一刻：priority_arb 一律挑 **index 最小** 的請求，沒有指標。
HSB 中的使用處：`dp_pkt_ts` 的時間戳寫入、`ctrl_bus_evt_fsm` 的事件服務順序（事件 0 最優先）、`eth_pkt` 的輸出仲裁（`axis_arb` `ARB_TYPE = "PRIORITY"`）。
