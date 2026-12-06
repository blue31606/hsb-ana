# `reset_sync`

位置：[`HOLOLINK_top`](../README.md) › [`reset_gen`](../reset_gen/README.md) › **`reset_sync`**（`u_apb_rst`）

## 功能綜觀

reset 同步器：非同步拉入 reset、同步解除；軟體 reset 或 PLL 未鎖定時也維持 reset。

原始碼：[`fpga/nv_hsb_ip/misc/reset_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv)（62 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![reset_sync block view](reset_sync.svg)](reset_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 內部運作

非同步 assert、同步 deassert 的 reset 同步器：`i_arst_n` 一拉低，所有級立刻進 reset；放開後 `i_srst | ~i_locked`（軟體 reset 或 PLL 尚未鎖定）經 `aasr_rst` → `aasr_rst_q` 兩級，對齊 `i_clk` 才放開 `o_arst_n`。PLL 失鎖時也會重新進 reset。

## 參考

<details markdown="1"><summary>埠（8）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_arst_n` | 輸入 | 1 |
| `i_srst` | 輸入 | 1 |
| `i_locked` | 輸入 | 1 |
| `o_arst` | 輸出 | 1 |
| `o_arst_n` | 輸出 | 1 |
| `o_srst` | 輸出 | 1 |
| `o_srst_n` | 輸出 | 1 |

</details>

被誰使用：[`reset_gen`](../reset_gen/README.md)（`u_apb_rst`、`u_hif_rst`、`u_sif_rx_rst`、`u_sif_tx_rst`、`u_ptp_rst`）
