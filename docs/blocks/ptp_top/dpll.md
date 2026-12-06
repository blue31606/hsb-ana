# `dpll`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`dpll`**（`u_dpll`）

## 功能綜觀

數位 PLL 的迴路濾波器（PI 控制器），位於 `ptp_top` 內。以 offset from master 為相位誤差，比例與積分兩條路徑相加得到頻率調整值 `fa_adj`，送給 `ptp_timer`。

原始碼：[`fpga/nv_hsb_ip/ptp/dpll.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv)（113 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![dpll block view](dpll.svg)](dpll.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 內部運作

數位 PLL 的迴路濾波器（PI 控制器）。輸入是相位誤差 `i_pd`；比例路徑把誤差算術右移 `cfg_gain_1` 位（`g1_pd`），積分路徑右移 `cfg_gain_2` 位後累加到 `acc_g2_pd`。兩者相加成頻率調整量 `o_fa`（比例 + 積分），在 `i_pd_vld` 後兩拍輸出並拉 `o_fa_vld`。`cfg_gain_x_en` 為 0 時對應路徑輸出 0（關閉積分時累加器也被清 0）。增益是 2 的冪次，用移位實作，不需乘法器。

## 參考

<details markdown="1"><summary>參數（1）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_FA` | `32` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_top`](README.md) | [`u_dpll`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L472) | `W_FA = W_FA` |

</details>

<details markdown="1"><summary>埠（10）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `cfg_gain_1_en` | 輸入 | 1 |
| `cfg_gain_2_en` | 輸入 | 1 |
| `cfg_gain_1` | 輸入 | `[31:0]` |
| `cfg_gain_2` | 輸入 | `[31:0]` |
| `i_pd_vld` | 輸入 | 1 |
| `i_pd` | 輸入 | `[W_FA-1:0]` |
| `o_fa_vld` | 輸出 | 1 |
| `o_fa` | 輸出 | `[W_FA-1:0]` |

</details>

被誰使用：[`ptp_top`](README.md)（`u_dpll`）
