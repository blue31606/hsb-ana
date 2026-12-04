# `ptp_calc`

圖例：藍色雙框是本身還有子 instance 的模組（點了會到它的頁面），白框是葉節點；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；灰色橢圓是本模組的埠；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；粗實線是 axis / APB，灰色虛線是其他訊號，棕色線是人工註解補上的關係。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_calc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv)（358 行）。上層：[`ptp_top`](README.md)（`u_ptp_calc`）。行為說明見 [ptp](../../modules/ptp.md)。

[![ptp_calc block view](ptp_calc.svg)](ptp_calc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動；雙框節點可點，連到該模組的頁面。原始檔：[`ptp_calc.dot`](ptp_calc.dot)。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_moving_avg` | `moving_avg` |  | [L338](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L338-L341) | [moving_avg](../lib/moving_avg.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | 15 條訊號 | `i_P2P`、`i_cfg_dly_asymm`、`i_dly_cf_ns`、`i_dly_follow_up_cf_ns`、`i_dly_ld`、`i_dly_t1_ts`、`i_dly_t2_ts`、`i_dly_t3_ts` …（共 15） |
| `其他（輸入）` | `u_moving_avg` | i_cfg_avg_fact | `i_cfg_avg_fact` |
| `u_moving_avg` | `其他（輸出）` | o_mean_dly, o_mean_dly_vld | `o_mean_dly`、`o_mean_dly_vld` |
| `本層邏輯` | `u_moving_avg` | mean_dly, mean_dly_vld | `mean_dly`、`mean_dly_vld` |
| `本層邏輯` | `其他（輸出）` | o_ofm, o_ofm_vld | `o_ofm`、`o_ofm_vld` |

</details>
