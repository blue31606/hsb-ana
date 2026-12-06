# `packetizer_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **暫存器**

## 概要

`packetizer_top` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x01000000`（Packetizer Register）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](packetizer_top-regs.svg)](packetizer_top-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

[原始碼 L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L90)。參數：`N_CTRL = pack_nctrl`（= 4）、`N_STAT = pack_nstat`（= 2）、`W_OFST = w_ofst`（= 8）。

**位址對照表**：基底 `0x01000000`（Packetizer Register）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x01000000` | `0x00` | `pack_scratch` | RW | `0x00000000` | [7:0] | `ctrl_reg[pack_scratch]` → [`static_pattern_index`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L138) |  |
| `0x01000004` | `0x04` | `pack_ram_addr` | RW | `0x00000000` | [15:0] | `ctrl_reg[pack_ram_addr]` → [`wr_addr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L128) |  |
| `0x01000008` | `0x08` | `pack_ram_data` | RW | `0x00000000` | [31:0] | `ctrl_reg[pack_ram_data]` → [`wr_data`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L129) |  |
| `0x0100000C` | `0x0C` | `pack_ctrl` | RW | `0x00000000` | [15:0] | `ctrl_reg[pack_ctrl]` → [`reg_ld_arr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L130) |  |
|  |  |  |  |  | [16] | `ctrl_reg[pack_ctrl]` → [`pad_enable`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L131) |  |
|  |  |  |  |  | [17] | `ctrl_reg[pack_ctrl]` → [`duplicate`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L132) |  |
| `0x01000080` | `0x80` | `pack_tvalid_cnt` | RO |  | [31:0] | `stat_reg[pack_tvalid_cnt-stat_ofst]` ← [`{'0,sif_tvalid_cnt}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L83) |  |
| `0x01000084` | `0x84` | `pack_psn_cnt` | RO |  | [31:0] | `stat_reg[pack_psn_cnt-stat_ofst]` ← [`{'0,sif_psn}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L84) |  |

`N_CTRL` = 4（RTL 用到 4 個）、`N_STAT` = 2（RTL 用到 2 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0100_0000` | [Packetizer Register](../packetizer_top/README.md#暫存器) | `packetizer_top` | 0x1_0000 / SIF RX（SENSOR_RX_IF_INST 個） | 6 |
