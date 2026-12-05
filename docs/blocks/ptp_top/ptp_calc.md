# `ptp_calc`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_calc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv)（358 行）。上層：[`ptp_top`](README.md)（`u_ptp_calc`）。行為說明見 [ptp](../../modules/ptp.md)。

[![ptp_calc block view](ptp_calc.svg)](ptp_calc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_moving_avg` | `moving_avg` |  | [L338](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L338-L341) | [moving_avg](../lib/moving_avg.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | i_P2P 等 15 條 | `i_P2P`、`i_cfg_dly_asymm`、`i_dly_cf_ns`、`i_dly_follow_up_cf_ns`、`i_dly_ld`、`i_dly_t1_ts`、`i_dly_t2_ts`、`i_dly_t3_ts` …（共 15） |
| `其他（輸入）` | `u_moving_avg` | i_cfg_avg_fact | `i_cfg_avg_fact` |
| `u_moving_avg` | `其他（輸出）` | o_mean_dly、o_mean_dly_vld | `o_mean_dly`、`o_mean_dly_vld` |
| `本層邏輯` | `u_moving_avg` | mean_dly、mean_dly_vld | `mean_dly`、`mean_dly_vld` |
| `本層邏輯` | `其他（輸出）` | o_ofm、o_ofm_vld | `o_ofm`、`o_ofm_vld` |

</details>
