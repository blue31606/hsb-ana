# `vec_to_axis_dyn_len`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`ptp_egress`](../ptp_top/ptp_egress.md) › **`vec_to_axis_dyn_len`**（`req_to_axis`）

## 功能綜觀

`vec_to_axis` 的可變長度版本：啟動時鎖存資料與 byte 長度，依長度決定送幾拍與最後一拍的 `tkeep`。

原始碼：[`fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv)（121 行）。分類：資料路徑・緩衝。

## 方塊圖

[![vec_to_axis_dyn_len block view](vec_to_axis_dyn_len.svg)](vec_to_axis_dyn_len.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 內部運作

長度可變版本的 vec_to_axis：`trigger` 上升沿時鎖存 `data`、`tuser` 與 `byte_len`，算出要送幾拍（`r_d_cycles`，不足一拍算一拍）與最後一拍的 `tkeep`（`~('1 << byte_len 的餘數)`）。之後每拍送 `r_data` 的第 `cnt` 段，最後一拍拉 `tlast`；長度剛好是整拍倍數時最後一拍 `tkeep` 全 1。`tuser` 整包都帶著觸發時的值，`is_busy` 表示正在送。

## 參考

<details markdown="1"><summary>參數（4）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `AXI_TKEEP` | `AXI_DWIDTH/8` |  |
| `DATA_WIDTH` | `288` |  |
| `W_USER` | `1` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_egress`](../ptp_top/ptp_egress.md) | [`req_to_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L60) | `AXI_DWIDTH = AXI_DWIDTH`、`W_USER = W_USER`、`DATA_WIDTH = PTP_EGRESS_WIDTH` |

</details>

<details markdown="1"><summary>埠（13）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `trigger` | 輸入 | 1 |
| `data` | 輸入 | `[DATA_WIDTH-1:0]` |
| `byte_len` | 輸入 | `[$clog2(DATA_WIDTH/8+1)-1:0]` |
| `tuser` | 輸入 | `[W_USER-1:0]` |
| `is_busy` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[(AXI_DWIDTH/8)-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

</details>

被誰使用：[`ptp_egress`](../ptp_top/ptp_egress.md)（`req_to_axis`）
