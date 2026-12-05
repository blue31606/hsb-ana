# `dpll`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`dpll`](dpll.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](dpll-logic.svg)](dpll-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `cfg_gain_1`、`cfg_gain_1_en`、`cfg_gain_2`、`cfg_gain_2_en`、`i_pd`、`i_pd_vld` |
| → | `其他（輸出埠）` | `o_fa`、`o_fa_vld` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv)）：

```systemverilog
L42   assign pd_vld = i_pd_vld;

L43   assign pd     = i_pd;

L58   assign g1_gain = cfg_gain_1[2:0];

L59   assign g2_gain = cfg_gain_2[2:0];

L60   assign g1_en   = cfg_gain_1_en;

L61   assign g2_en   = cfg_gain_2_en;

L109  assign o_fa_vld = fa_vld;

L110  assign o_fa     = fa;
```

行號連結：[L42](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L42-L42)、[L43](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L43-L43)、[L58](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L58-L58)、[L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L59-L59)、[L60](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L60-L60)、[L61](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L61-L61)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L109-L109)、[L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L110-L110)
