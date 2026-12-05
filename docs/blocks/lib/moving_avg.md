# `moving_avg`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`ptp_calc`](../ptp_top/ptp_calc.md) › **`moving_avg`**（`u_moving_avg`）

原始碼：[`fpga/nv_hsb_ip/misc/moving_avg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv)（156 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![moving_avg block view](moving_avg.svg)](moving_avg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](moving_avg-logic.md) | 2^N 點滑動平均（N = `i_cfg_avg_fact`）。 |

## 運作

2^N 點滑動平均（N = `i_cfg_avg_fact`）。每個輸入樣本先加進累加和 `data_sum_r`，同時寫進延遲 FIFO `dly_buffer`。收滿 2^N 個樣本後（`is_cnt`）每來一個新樣本：SUM 狀態讀出 FIFO 最舊的樣本，AVG 狀態把它取負放進 `data_reg`（下一拍從和中扣掉），並輸出 `avg_data = data_sum_r >> N`；SUB 狀態結束這一輪。改變 N 時清空和與 FIFO 重新累積；N = 0 時直接輸出輸入值。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `32` |  |
| `MAX_AVG_FACTOR` | `3` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_calc`](../ptp_top/ptp_calc.md) | [`u_moving_avg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L341) | `W_DATA = W_DLY`、`MAX_AVG_FACTOR = 3` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `dly_buffer` | [`sc_fifo`](sc_fifo.md) |  | [L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L129-L135) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `dly_buffer` | `本層邏輯` | fifo_rddata、fifo_rdval | `fifo_rddata`、`fifo_rdval` |
| `其他（輸入）` | `本層邏輯` | i_cfg_avg_fact 等 3 條 | `i_cfg_avg_fact`、`i_data`、`i_data_vld` |
| `本層邏輯` | `dly_buffer` | data_reg 等 3 條 | `data_reg`、`fifo_rden`、`fifo_wren` |
| `本層邏輯` | `其他（輸出）` | o_data、o_data_vld | `o_data`、`o_data_vld` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_cfg_avg_fact` | 輸入 | `[1:0]` |
| `i_data` | 輸入 | `[W_DATA-1:0]` |
| `i_data_vld` | 輸入 | 1 |
| `o_data` | 輸出 | `[W_DATA-1:0]` |
| `o_data_vld` | 輸出 | 1 |

## 被誰使用

- [`ptp_calc`](../ptp_top/ptp_calc.md)：`u_moving_avg`
