# `ptp_timer`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_timer`**（`u_ptp_timer`）

## 功能綜觀

**PTP 本地時鐘，位於 `ptp_top` 內。** `{sec, nano_sec}` 加上小數奈秒，每拍加上標稱增量與 DPLL 的頻率調整；收到載入要求時直接設為 master 時間；輸出 PPS。

## 方塊圖

[![ptp_timer block view](ptp_timer.svg)](ptp_timer.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

**PTP 本地時鐘**：`{sec, nano_sec}`，奈秒帶 `W_FRAC_NS` 位小數。每拍加上增量 `inc`（標稱值加 DPLL 的頻率調整 `i_fa_adj`），所以頻率可以微調。提前一拍算好「加兩次增量」的 `nano_sec_2inc_r`，並比較是否超過 10^9（`nano_sec_gt_bil`）：超過時秒數加一、奈秒減 10^9（小數保留），同時輸出一拍 `o_pps`。`i_sync_ts_vld` 時直接把時間設成 `i_sync_ts`（粗同步：秒與奈秒，小數清 0）。`o_dly_asymm_ns` 是累積的非對稱延遲修正取整數奈秒部分。

## 相關

被誰使用：[`ptp_top`](README.md)（`u_ptp_timer`）
