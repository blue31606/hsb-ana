# `roce_ack`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › [`roce_ack`](roce_ack.md) › **暫存器**

## 概要

`roce_ack` 的 APB 暫存器：`u_host_qp_ram`（s_apb_ram）。基底：`0x00003000`（RoCE QP RAM（APB RAM 2））。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](roce_ack-regs.svg)](roce_ack-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_host_qp_ram`（s_apb_ram）

[原始碼 L553](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L553)。參數：`R_CTRL = 2`、`R_WIDTH = 32`、`R_TOTL = 2*4`（= 8）。

APB 可讀寫的 RAM：2 字 × 32 bit，APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。基底 `0x00003000`（RoCE QP RAM（APB RAM 2））。

### 位址對照表

固定只有 2 word（`R_CTRL = 2`），以 SIF TX 編號的最低位讀取，所以 SIF TX 2、3 會讀到 0、1 的內容（）。只有 host 埠 0 的 RAM 回應 APB 讀取。

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `0x00003000` | `0x000` | SIF TX 0（以及 2） | [23:0]<br/>[28:24] | host 端 QP（ACK / NAK 的目的 QP）<br/>RNR NAK 的 RNR timer |
| `0x00003004` | `0x004` | SIF TX 1（以及 3） | [23:0]<br/>[28:24] | 同上 |

使用端的接線：

| 埠 | 接到 |
|---|---|
| `i_addr` | `host_qp_addr` |
| `o_rd_data` | `host_qp_data` |
| `o_rd_data_valid` | `host_qp_rd_valid` |
| `i_wr_data` | `'0` |
| `i_wr_en` | `'0` |
| `i_rd_en` | `host_qp_rd_en` |

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_3000` | [RoCE QP RAM（APB RAM 2）](../rx_parser/roce_ack.md) | `roce_ack` | - | 1 |
