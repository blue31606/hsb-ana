# `dpll`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`dpll`**（`u_dpll`）

## 功能綜觀

**數位 PLL 的迴路濾波器（PI 控制器），位於 `ptp_top` 內。** 以 offset from master 為相位誤差，比例與積分兩條路徑相加得到頻率調整值 `fa_adj`，送給 `ptp_timer`。

## 方塊圖

[![dpll block view](dpll.svg)](dpll.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**數位 PLL 的迴路濾波器（PI 控制器）。** 輸入是相位誤差 `i_pd`；比例路徑把誤差算術右移 `cfg_gain_1` 位（`g1_pd`），積分路徑右移 `cfg_gain_2` 位後累加到 `acc_g2_pd`。兩者相加成頻率調整量 `o_fa`（比例 + 積分），在 `i_pd_vld` 後兩拍輸出並拉 `o_fa_vld`。`cfg_gain_x_en` 為 0 時對應路徑輸出 0（關閉積分時累加器也被清 0）。增益是 2 的冪次，用移位實作，不需乘法器。

## 相關

被誰使用：[`ptp_top`](README.md)（`u_dpll`）
