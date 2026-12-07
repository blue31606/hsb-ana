# `rrarb`

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › **`rrarb`**（`u_rrarb_host`）

## 功能綜觀

輪流（round-robin）仲裁器：上一拍的持有者請求還在就繼續授權給它（`idle` 為 1 時才換人），否則從上次授權者的下一個開始找第一個有請求者。

## 方塊圖

[![rrarb block view](rrarb.svg)](rrarb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

各機制的說明頁：

- [授權規則](rrarb-grant.md)：上一拍的持有者 req 還在就繼續給它

分組式輪詢（round-robin）仲裁器。`ptr` 指向上次得到授權者的下一個；請求分成 `N_GROUP` 組、每組 `GROUP_SIZE` 個，以降低大量請求時的邏輯深度。勝出順序：指標所在組裡、指標之後的請求（`ptr_hi`）→ 指標之後的組（`after_group`）→ 指標之前的組（`before_group`）→ 指標所在組裡、指標之前的請求（`ptr_lo`）——效果等同把所有請求攤平後從指標開始找第一個。鎖定規則與 priority_arb 相同：上一拍的授權仍在請求、或 `STICKY_EN` 且不 idle 時沿用 `gnt_d1` / `gnt_idx_d1`；不 idle 又沒鎖時輸出 0。只在 `idle` 時更新指標到這次授權者的下一個，所以每個請求者輪流得到一個完整封包。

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
- `apb_switch` 的 `rrarb_inst` 傳入 `0`
- `axis_arb` 的 `axis_arb` 傳入 `STICKY_EN`

## 相關

被誰使用：[`dp_pkt_top`](../dp_pkt_top/README.md)（`axis_sif_arb`）；[`apb_switch`](apb_switch.md)（`rrarb_inst`）；[`axis_arb`](axis_arb.md)（`axis_arb`）；[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_rrarb_host`、`u_rrarb_sensor`）；[`routing_table`](../routing_table/README.md)（`u_rrarb_host`、`u_rrarb_sensor`）
