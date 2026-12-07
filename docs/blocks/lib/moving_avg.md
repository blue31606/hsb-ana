# `moving_avg`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`ptp_calc`](../ptp_top/ptp_calc.md) › **`moving_avg`**（`u_moving_avg`）

## 功能綜觀

2^N 點滑動平均（N 由設定決定）：新樣本加入累加和，最舊的樣本從延遲 FIFO 取出並扣除，輸出累加和右移 N 位。

## 方塊圖

[![moving_avg block view](moving_avg.svg)](moving_avg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `dly_buffer` | [`sc_fifo`](sc_fifo.md) | 存最近 N 筆樣本 |
| 本層邏輯：本層邏輯 | — | 2^N 點滑動平均（N = `i_cfg_avg_fact`）。 |

### `dly_buffer`（sc_fifo）

存最近 N 筆樣本；新樣本加入總和時，最舊的樣本由這裡讀出並從總和扣除。

### 本層邏輯：本層邏輯

2^N 點滑動平均（N = `i_cfg_avg_fact`）。每個輸入樣本先加進累加和 `data_sum_r`，同時寫進延遲 FIFO `dly_buffer`。收滿 2^N 個樣本後（`is_cnt`）每來一個新樣本：SUM 狀態讀出 FIFO 最舊的樣本，AVG 狀態把它取負放進 `data_reg`（下一拍從和中扣掉），並輸出 `avg_data = data_sum_r >> N`；SUB 狀態結束這一輪。改變 N 時清空和與 FIFO 重新累積；N = 0 時直接輸出輸入值。

## 相關

被誰使用：[`ptp_calc`](../ptp_top/ptp_calc.md)（`u_moving_avg`）
