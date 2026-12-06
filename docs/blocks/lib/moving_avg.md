# `moving_avg`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`ptp_calc`](../ptp_top/ptp_calc.md) › **`moving_avg`**（`u_moving_avg`）

## 功能綜觀

2^N 點滑動平均（N 由設定決定）：新樣本加入累加和，最舊的樣本從延遲 FIFO 取出並扣除，輸出累加和右移 N 位。

原始碼：[`fpga/nv_hsb_ip/misc/moving_avg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv)（156 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![moving_avg block view](moving_avg.svg)](moving_avg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `dly_buffer` | [`sc_fifo`](sc_fifo.md) | 存最近 N 筆樣本 |
| 本層邏輯「本層邏輯」 | — | 2^N 點滑動平均（N = `i_cfg_avg_fact`）。 |

### `dly_buffer`（sc_fifo）

存最近 N 筆樣本；新樣本加入總和時，最舊的樣本由這裡讀出並從總和扣除。

- 輸入來自：本層邏輯「本層邏輯」（data_reg 等 3 條）
- 輸出送往：本層邏輯「本層邏輯」（fifo_rddata、fifo_rdval）
- 參數：`DATA_WIDTH = W_DATA`、`FIFO_DEPTH = AVG_DEPTH`、`ALMOST_FULL = AVG_DEPTH - 2`、`ALMOST_EMPTY = 2`、`MEM_STYLE = "AUTO"`
- 原始碼：[L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L129-L135)

### 本層邏輯「本層邏輯」

2^N 點滑動平均（N = `i_cfg_avg_fact`）。每個輸入樣本先加進累加和 `data_sum_r`，同時寫進延遲 FIFO `dly_buffer`。收滿 2^N 個樣本後（`is_cnt`）每來一個新樣本：SUM 狀態讀出 FIFO 最舊的樣本，AVG 狀態把它取負放進 `data_reg`（下一拍從和中扣掉），並輸出 `avg_data = data_sum_r >> N`；SUB 狀態結束這一輪。改變 N 時清空和與 FIFO 重新累積；N = 0 時直接輸出輸入值。

- 輸入來自：`dly_buffer`（fifo_rddata、fifo_rdval）；本模組的輸入埠（i_cfg_avg_fact 等 3 條）
- 輸出送往：`dly_buffer`（data_reg 等 3 條）；本模組的輸出埠（o_data、o_data_vld）
- 詳細說明：[本層邏輯](moving_avg-logic.md)

## 參考

<details markdown="1"><summary>參數（2）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `32` |  |
| `MAX_AVG_FACTOR` | `3` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_calc`](../ptp_top/ptp_calc.md) | [`u_moving_avg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L341) | `W_DATA = W_DLY`、`MAX_AVG_FACTOR = 3` |

</details>

<details markdown="1"><summary>連線明細（4）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `dly_buffer` | `本層邏輯` | fifo_rddata、fifo_rdval | `fifo_rddata`、`fifo_rdval` |
| `其他（輸入）` | `本層邏輯` | i_cfg_avg_fact 等 3 條 | `i_cfg_avg_fact`、`i_data`、`i_data_vld` |
| `本層邏輯` | `dly_buffer` | data_reg 等 3 條 | `data_reg`、`fifo_rden`、`fifo_wren` |
| `本層邏輯` | `其他（輸出）` | o_data、o_data_vld | `o_data`、`o_data_vld` |

</details>

<details markdown="1"><summary>埠（7）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_cfg_avg_fact` | 輸入 | `[1:0]` |
| `i_data` | 輸入 | `[W_DATA-1:0]` |
| `i_data_vld` | 輸入 | 1 |
| `o_data` | 輸出 | `[W_DATA-1:0]` |
| `o_data_vld` | 輸出 | 1 |

</details>

被誰使用：[`ptp_calc`](../ptp_top/ptp_calc.md)（`u_moving_avg`）
