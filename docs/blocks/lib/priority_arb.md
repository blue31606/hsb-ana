# `priority_arb`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › **`priority_arb`**（`axis_arb`）

## 功能綜觀

**優先權仲裁器：與 `rrarb` 相同的鎖定規則，換人時選編號最小的請求者。**

## 方塊圖

[![priority_arb block view](priority_arb.svg)](priority_arb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

各機制的說明頁：

- [授權規則](priority_arb-grant.md)：與 `rrarb` 同樣的 lock 規則，挑新的時取 index 最小的 req。

**固定優先權仲裁加上鎖定**：`out` 是 `req` 的 find-first（最低位優先）。上一拍的授權 `gnt_d1` 若仍在請求，或 `STICKY_EN` 時匯流排不是 idle，就鎖住沿用 `gnt_d1`；不鎖且非 idle 時輸出 0（等目前封包結束）；idle 時才給新的最高優先請求。換句話說：封包進行中不換人，封包之間才重新比優先權。

## 相關

被誰使用：[`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)（`u_priority_arb`）；[`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md)（`u_priority_arb`）；[`axis_arb`](axis_arb.md)（`axis_arb`）
