# `packetizer_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **暫存器**

[![暫存器](packetizer_top-regs.svg)](packetizer_top-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L90)。參數：`N_CTRL = pack_nctrl`（= 4）、`N_STAT = pack_nstat`（= 2）、`W_OFST = w_ofst`（= 8）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x00` | 控制（RW） | `ctrl_reg[pack_scratch]` | [L138](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L138) `assign static_pattern_index = ctrl_reg[pack_scratch][7:0];` |
| `0x04` | 控制（RW） | `ctrl_reg[pack_ram_addr]` | [L128](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L128) `assign wr_addr = ctrl_reg[pack_ram_addr][15:0];` |
| `0x08` | 控制（RW） | `ctrl_reg[pack_ram_data]` | [L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L129) `assign wr_data = ctrl_reg[pack_ram_data][31:0];` |
| `0x0C` | 控制（RW） | `ctrl_reg[pack_ctrl]` | [L130](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L130) `assign reg_ld_arr = ctrl_reg[pack_ctrl][15:0];`<br/>[L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L131) `assign pad_enable = ctrl_reg[pack_ctrl][16];`<br/>[L132](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L132) `assign duplicate = ctrl_reg[pack_ctrl][17];` |
| `0x80` | 狀態（RO） | `stat_reg[pack_tvalid_cnt-stat_ofst]` | [L83](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L83) `assign stat_reg[pack_tvalid_cnt-stat_ofst] = {'0,sif_tvalid_cnt};` |
| `0x84` | 狀態（RO） | `stat_reg[pack_psn_cnt-stat_ofst]` | [L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L84) `assign stat_reg[pack_psn_cnt-stat_ofst] = {'0,sif_psn};` |

`N_CTRL` = 4（RTL 用到 4 個）、`N_STAT` = 2（RTL 用到 2 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0100_0000` | [Packetizer Register](../packetizer_top/README.md#暫存器) | `packetizer_top` | 0x1_0000 / SIF RX（SENSOR_RX_IF_INST 個） | 6 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0100_0000` | [`pack_scratch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L252) | RW | `0x00000000` | [Packetizer Register](../packetizer_top/README.md#暫存器) |  |
| `0x0100_0004` | [`pack_ram_addr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L253) | RW | `0x00000000` | [Packetizer Register](../packetizer_top/README.md#暫存器) |  |
| `0x0100_0008` | [`pack_ram_data`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L254) | RW | `0x00000000` | [Packetizer Register](../packetizer_top/README.md#暫存器) |  |
| `0x0100_000C` | [`pack_ctrl`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L255) | RW | `0x00000000` | [Packetizer Register](../packetizer_top/README.md#暫存器) |  |
| `0x0100_0080` | [`pack_tvalid_cnt`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L257) | RO |  | [Packetizer Register](../packetizer_top/README.md#暫存器) |  |
| `0x0100_0084` | [`pack_psn_cnt`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L258) | RO |  | [Packetizer Register](../packetizer_top/README.md#暫存器) |  |
