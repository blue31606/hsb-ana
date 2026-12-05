# `roce_ack`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › [`roce_ack`](roce_ack.md) › **暫存器**

[![暫存器](roce_ack-regs.svg)](roce_ack-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_host_qp_ram`（s_apb_ram）

[原始碼 L553](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L553)。參數：`R_CTRL = 2`、`R_WIDTH = 32`、`R_TOTL = 2*4`（= 8）。

APB 可讀寫的 RAM：2 字 × 32 bit，APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。

| 埠 | 接到 |
|---|---|
| `i_addr` | `host_qp_addr` |
| `o_rd_data` | `host_qp_data` |
| `o_rd_data_valid` | `host_qp_rd_valid` |
| `i_wr_data` | `'0` |
| `i_wr_en` | `'0` |
| `i_rd_en` | `host_qp_rd_en` |

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_3000` | [RoCE QP RAM（APB RAM 2）](../rx_parser/roce_ack.md) | `roce_ack` | - | 1 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0000_3000` | `QP 資訊` | RW |  | [RoCE QP RAM（APB RAM 2）](../rx_parser/roce_ack.md) | SIF_TX_ROCE_RC_ENABLE 時使用；只有 host 0 的 RAM 回應讀取 |
