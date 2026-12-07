# `ptp_calc`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_calc`**（`u_ptp_calc`）

## 功能綜觀

PTP 的 offset 與路徑延遲計算，位於 `ptp_top` 內。由 Sync 與延遲量測的時間戳（扣除 correctionField 與非對稱延遲）算出 mean path delay（經移動平均）與 offset from master，輸出給 `dpll`。

## 方塊圖

[![ptp_calc block view](ptp_calc.svg)](ptp_calc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_moving_avg` | [`moving_avg`](../lib/moving_avg.md) | 對 mean path delay 做移動平均，平均長度由 `i_cfg_avg_fact` 設定。 |
| 本層邏輯：本層邏輯 | — | PTP 的 offset 與路徑延遲計算，兩個獨立的狀態機。 |

### `u_moving_avg`（moving_avg）

對 mean path delay 做移動平均，平均長度由 `i_cfg_avg_fact` 設定。

### 本層邏輯：本層邏輯

PTP 的 offset 與路徑延遲計算，兩個獨立的狀態機。共同前處理：`dly_asymm` = 設定的非對稱延遲 + IP 內部非對稱；`sync_cf` = Sync 與 Follow_Up 的 correctionField 相加；`dly_cf` 同理。每個時間戳 `{sec, ns}` 都先換算成以奈秒為單位的定點數（`*_TS*_MULTI` 狀態用多拍乘法器，等 `sync_timer_done` / `dly_timer_done`）。Sync 路徑：`i_sync_ld` 時取 t1（master 送出）、t2（本地收到），算 `t1 − t2`，加上 correctionField 得 `ofm_no_dly`，再加非對稱修正，最後加上平均路徑延遲 `mean_dly_avg`，輸出 offset `o_ofm`（給 DPLL 當相位誤差）。Delay 路徑：E2E 模式下 t1/t2 是 Delay_Req 的兩端時間，差值加 CF 成 `dly_sm`，另一半直接用 Sync 路徑的 `ofm_no_dly`；P2P 模式另外取 t3/t4 算 `dly_ms`。兩者相加取絕對值再除以 2 成 `mean_dly`，送 `u_moving_avg` 平滑後回到 offset 計算。

## 相關

被誰使用：[`ptp_top`](README.md)（`u_ptp_calc`）
