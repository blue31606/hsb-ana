# `ecb_rdwr_ctrl`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ecb_rdwr_ctrl`](ecb_rdwr_ctrl.md) › **暫存器**

[![暫存器](ecb_rdwr_ctrl-regs.svg)](ecb_rdwr_ctrl-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L80)。參數：`N_CTRL = ecb_nctrl`（= 6）、`N_STAT = ecb_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x04` | 控制（RW） | `ctrl_reg[ecb_addr_lsb]` | [L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L93) `assign roce_vaddr = {ctrl_reg[ecb_addr_msb][31:0], ctrl_reg[ecb_addr_lsb][31:0]};` |
| `0x08` | 控制（RW） | `ctrl_reg[ecb_addr_msb]` | [L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L93) `assign roce_vaddr = {ctrl_reg[ecb_addr_msb][31:0], ctrl_reg[ecb_addr_lsb][31:0]};` |
| `0x0C` | 控制（RW） | `ctrl_reg[ecb_rkey]` | [L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L94) `assign roce_rkey = ctrl_reg[ecb_rkey][31:0];` |
| `0x10` | 控制（RW） | `ctrl_reg[ecb_pkey]` | [L95](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L95) `assign roce_pkey = ctrl_reg[ecb_pkey][15:0];` |
| `0x14` | 控制（RW） | `ctrl_reg[ecb_dest_qp]` | [L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L96) `assign roce_dest_qp = ctrl_reg[ecb_dest_qp][23:0];` |
| `0x80` | 狀態（RO） | `stat_reg[ecb_stat-stat_ofst]` | [L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L68) `assign stat_reg[ecb_stat-stat_ofst] = '{default:0};` |

`N_CTRL` = 6（RTL 用到 5 個）、`N_STAT` = 1（RTL 用到 1 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_0300` | [ECB](../rx_ls_parser/README.md#暫存器) | `ecb_rdwr_ctrl` | - | 7 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0000_0300` | [`ecb_scratch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L196) | RW | `0x00000000` | [ECB](../rx_ls_parser/README.md#暫存器) |  |
| `0x0000_0304` | [`ecb_addr_lsb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L197) | RW | `0x00000000` | [ECB](../rx_ls_parser/README.md#暫存器) | ⚠️ 原始碼註解寫 `0x0008` |
| `0x0000_0308` | [`ecb_addr_msb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L198) | RW | `0x00000000` | [ECB](../rx_ls_parser/README.md#暫存器) | ⚠️ 原始碼註解寫 `0x0004` |
| `0x0000_030C` | [`ecb_rkey`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L199) | RW | `0x00000000` | [ECB](../rx_ls_parser/README.md#暫存器) |  |
| `0x0000_0310` | [`ecb_pkey`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L200) | RW | `0x00000000` | [ECB](../rx_ls_parser/README.md#暫存器) |  |
| `0x0000_0314` | [`ecb_dest_qp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L201) | RW | `0x00000000` | [ECB](../rx_ls_parser/README.md#暫存器) |  |
| `0x0000_0380` | [`ecb_stat`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L203) | RO |  | [ECB](../rx_ls_parser/README.md#暫存器) |  |
