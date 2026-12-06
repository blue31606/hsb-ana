# `ptp_calc`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_calc`**（`u_ptp_calc`）

## 功能綜觀

PTP 的 offset 與路徑延遲計算，位於 `ptp_top` 內。由 Sync 與延遲量測的時間戳（扣除 correctionField 與非對稱延遲）算出 mean path delay（經移動平均）與 offset from master，輸出給 `dpll`。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_calc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv)（358 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![ptp_calc block view](ptp_calc.svg)](ptp_calc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_moving_avg` | [`moving_avg`](../lib/moving_avg.md) | 對 mean path delay 做移動平均，平均長度由 `i_cfg_avg_fact` 設定。 |
| 本層邏輯「本層邏輯」 | — | PTP 的 offset 與路徑延遲計算，兩個獨立的狀態機。 |

### `u_moving_avg`（moving_avg）

對 mean path delay 做移動平均，平均長度由 `i_cfg_avg_fact` 設定。

- 輸入來自：本模組的輸入埠（i_cfg_avg_fact）；本層邏輯「本層邏輯」（mean_dly、mean_dly_vld）
- 輸出送往：本模組的輸出埠（o_mean_dly、o_mean_dly_vld）
- 參數：`W_DATA = W_DLY`、`MAX_AVG_FACTOR = 3`
- 原始碼：[L338](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L338-L341)

### 本層邏輯「本層邏輯」

PTP 的 offset 與路徑延遲計算，兩個獨立的狀態機。共同前處理：`dly_asymm` = 設定的非對稱延遲 + IP 內部非對稱；`sync_cf` = Sync 與 Follow_Up 的 correctionField 相加；`dly_cf` 同理。每個時間戳 `{sec, ns}` 都先換算成以奈秒為單位的定點數（`*_TS*_MULTI` 狀態用多拍乘法器，等 `sync_timer_done` / `dly_timer_done`）。Sync 路徑：`i_sync_ld` 時取 t1（master 送出）、t2（本地收到），算 `t1 − t2`，加上 correctionField 得 `ofm_no_dly`，再加非對稱修正，最後加上平均路徑延遲 `mean_dly_avg`，輸出 offset `o_ofm`（給 DPLL 當相位誤差）。Delay 路徑：E2E 模式下 t1/t2 是 Delay_Req 的兩端時間，差值加 CF 成 `dly_sm`，另一半直接用 Sync 路徑的 `ofm_no_dly`；P2P 模式另外取 t3/t4 算 `dly_ms`。兩者相加取絕對值再除以 2 成 `mean_dly`，送 `u_moving_avg` 平滑後回到 offset 計算。

- 輸入來自：本模組的輸入埠（i_P2P 等 15 條）
- 輸出送往：`u_moving_avg`（mean_dly、mean_dly_vld）；本模組的輸出埠（o_ofm、o_ofm_vld）
- 詳細說明：[本層邏輯](ptp_calc-logic.md)

## 參考

<details markdown="1"><summary>參數（2）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DLY` | `32` |  |
| `W_OFM` | `32` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_top`](README.md) | [`u_ptp_calc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L442) | `W_DLY = W_DLY`、`W_OFM = W_OFM` |

</details>

<details markdown="1"><summary>連線明細（5）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | i_P2P 等 15 條 | `i_P2P`、`i_cfg_dly_asymm`、`i_dly_cf_ns`、`i_dly_follow_up_cf_ns`、`i_dly_ld`、`i_dly_t1_ts`、`i_dly_t2_ts`、`i_dly_t3_ts` …（共 15） |
| `其他（輸入）` | `u_moving_avg` | i_cfg_avg_fact | `i_cfg_avg_fact` |
| `u_moving_avg` | `其他（輸出）` | o_mean_dly、o_mean_dly_vld | `o_mean_dly`、`o_mean_dly_vld` |
| `本層邏輯` | `u_moving_avg` | mean_dly、mean_dly_vld | `mean_dly`、`mean_dly_vld` |
| `本層邏輯` | `其他（輸出）` | o_ofm、o_ofm_vld | `o_ofm`、`o_ofm_vld` |

</details>

<details markdown="1"><summary>埠（22）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_cfg_avg_fact` | 輸入 | `[1:0]` |
| `i_cfg_dly_asymm` | 輸入 | `[31:0]` |
| `i_ip_dly_asymm` | 輸入 | `[W_DLY-1:0]` |
| `i_P2P` | 輸入 | 1 |
| `i_sync_t1_ts` | 輸入 | `[79:0]` |
| `i_sync_t2_ts` | 輸入 | `[79:0]` |
| `i_sync_cf_ns` | 輸入 | `[47:0]` |
| `i_follow_up_cf_ns` | 輸入 | `[47:0]` |
| `i_sync_ld` | 輸入 | 1 |
| `o_ofm` | 輸出 | `[W_OFM-1:0]` |
| `o_ofm_vld` | 輸出 | 1 |
| `i_dly_t1_ts` | 輸入 | `[79:0]` |
| `i_dly_t2_ts` | 輸入 | `[79:0]` |
| `i_dly_t3_ts` | 輸入 | `[79:0]` |
| `i_dly_t4_ts` | 輸入 | `[79:0]` |
| `i_dly_cf_ns` | 輸入 | `[47:0]` |
| `i_dly_follow_up_cf_ns` | 輸入 | `[47:0]` |
| `i_dly_ld` | 輸入 | 1 |
| `o_mean_dly` | 輸出 | `[W_DLY-1:0]` |
| `o_mean_dly_vld` | 輸出 | 1 |

</details>

被誰使用：[`ptp_top`](README.md)（`u_ptp_calc`）
