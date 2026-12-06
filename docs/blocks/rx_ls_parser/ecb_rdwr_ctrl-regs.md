# `ecb_rdwr_ctrl`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ecb_rdwr_ctrl`](ecb_rdwr_ctrl.md) › **暫存器**

## 概要

`ecb_rdwr_ctrl` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x00000300`（ECB）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](ecb_rdwr_ctrl-regs.svg)](ecb_rdwr_ctrl-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

[原始碼 L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L80)。參數：`N_CTRL = ecb_nctrl`（= 6）、`N_STAT = ecb_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x00000300`（ECB）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x00000300` | `0x00` | `ecb_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x00000304` | `0x04` | `ecb_addr_lsb` | RW | `0x00000000` | [31:0] | `ctrl_reg[ecb_addr_lsb]` → [`roce_vaddr[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L93) | 原始碼註解寫 `0x0008` |
| `0x00000308` | `0x08` | `ecb_addr_msb` | RW | `0x00000000` | [31:0] | `ctrl_reg[ecb_addr_msb]` → [`roce_vaddr[63:32]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L93) | 原始碼註解寫 `0x0004` |
| `0x0000030C` | `0x0C` | `ecb_rkey` | RW | `0x00000000` | [31:0] | `ctrl_reg[ecb_rkey]` → [`roce_rkey`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L94) |  |
| `0x00000310` | `0x10` | `ecb_pkey` | RW | `0x00000000` | [15:0] | `ctrl_reg[ecb_pkey]` → [`roce_pkey`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L95) |  |
| `0x00000314` | `0x14` | `ecb_dest_qp` | RW | `0x00000000` | [23:0] | `ctrl_reg[ecb_dest_qp]` → [`roce_dest_qp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L96) |  |
| `0x00000380` | `0x80` | `ecb_stat` | RO |  | [31:0] | `stat_reg[ecb_stat-stat_ofst]` ← [`'{default:0}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L68) |  |

`N_CTRL` = 6（RTL 用到 5 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_0300` | [ECB](../rx_ls_parser/README.md#暫存器) | `ecb_rdwr_ctrl` | - | 7 |
