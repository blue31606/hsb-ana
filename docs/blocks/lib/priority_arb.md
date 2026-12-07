# `priority_arb`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › **`priority_arb`**（`axis_arb`）

## 功能綜觀

優先權仲裁器：與 `rrarb` 相同的鎖定規則，換人時選編號最小的請求者。

## 方塊圖

[![priority_arb block view](priority_arb.svg)](priority_arb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

各機制的說明頁：

- [授權規則](priority_arb-grant.md)：與 `rrarb` 同樣的 lock 規則，挑新的時取 index 最小的 req。

固定優先權仲裁加上鎖定：`out` 是 `req` 的 find-first（最低位優先）。上一拍的授權 `gnt_d1` 若仍在請求，或 `STICKY_EN` 時匯流排不是 idle，就鎖住沿用 `gnt_d1`；不鎖且非 idle 時輸出 0（等目前封包結束）；idle 時才給新的最高優先請求。換句話說：封包進行中不換人，封包之間才重新比優先權。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

只改變本模組自己邏輯的條件：定義了 `ASSERT_ON`。

設定值：

- `ASSERT_ON`：各板級都未定義

### `PORT_EN`

SVA 區塊：`PORT_EN[r] = 1` 的輸入才檢查請求會撤銷、授權鎖定等 assertion。

只改變本模組自己邏輯的條件：`PORT_EN[r]`。

設定值：

- `PORT_EN` 預設 `{WIDTH{1'b1}}`

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只改變本模組自己邏輯的條件：未定義 `SIMULATION`。

設定值：

- `SIMULATION`：各板級都未定義

### `STICKY_EN`

SVA 區塊：`STICKY_EN = 0` 時額外檢查「有授權必有請求」。

只改變本模組自己邏輯的條件：`!STICKY_EN`。

設定值：

- `STICKY_EN` 預設 `0`
- `axis_arb` 的 `axis_arb` 傳入 `STICKY_EN`

## 相關

被誰使用：[`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)（`u_priority_arb`）；[`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md)（`u_priority_arb`）；[`axis_arb`](axis_arb.md)（`axis_arb`）
