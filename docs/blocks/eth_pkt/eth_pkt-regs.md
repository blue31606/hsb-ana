# `eth_pkt`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](README.md) › **暫存器**

[![暫存器](eth_pkt-regs.svg)](eth_pkt-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L64)。參數：`N_CTRL = eth_pkt_nctrl`（= 3）、`N_STAT = eth_pkt_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x80` | 狀態（RO） | `stat_reg[eth_pkt_stat-stat_ofst]` | [L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L57) `assign stat_reg[eth_pkt_stat-stat_ofst] = '{default:0};` |

`N_CTRL` = 3（RTL 用到 0 個）、`N_STAT` = 1（RTL 用到 1 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0200_0100` | [Ethernet Packet](../eth_pkt/README.md#暫存器) | `eth_pkt` | 0x1_0000 / host（HOST_IF_INST 個） | 4 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0200_0100` | [`eth_pkt_scratch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L181) | RW | `0x00000000` | [Ethernet Packet](../eth_pkt/README.md#暫存器) |  |
| `0x0200_0104` | [`eth_pkt_ctrl`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L182) | RW | `0x00000000` | [Ethernet Packet](../eth_pkt/README.md#暫存器) |  |
| `0x0200_0108` | [`eth_pkt_hp_cnt`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L183) | RW | `0x00000000` | [Ethernet Packet](../eth_pkt/README.md#暫存器) |  |
| `0x0200_0180` | [`eth_pkt_stat`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L186) | RO |  | [Ethernet Packet](../eth_pkt/README.md#暫存器) |  |
