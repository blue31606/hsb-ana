# `dp_pkt_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **暫存器**

[![暫存器](dp_pkt_top-regs.svg)](dp_pkt_top-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L131)。參數：`N_CTRL = dp_pkt_nctrl`（= 6）、`N_STAT = dp_pkt_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SYNC_CLK = SYNC_CLK`（= 0）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x04` | 控制（RW） | `ctrl_reg[dp_pkt_len]` | [L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L146) `assign eth_pkt_len [i] = ctrl_reg[dp_pkt_len][7:0];` |
| `0x08` | 控制（RW） | `ctrl_reg[dp_pkt_dev_udp_port]` | [L144](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L144) `assign w_dev_udp_port [i] = ctrl_reg[dp_pkt_dev_udp_port][15:0];` |
| `0x0C` | 控制（RW） | `ctrl_reg[dp_pkt_vip_mask]` | [L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L145) `assign vp_mask [i] = ctrl_reg[dp_pkt_vip_mask];` |
| `0x10` | 控制（RW） | `ctrl_reg[dp_pkt_crc_xor]` | [L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L147) `assign crc_xor [i] = ctrl_reg[dp_pkt_crc_xor];` |
| `0x80` | 狀態（RO） | `stat_reg[0]` | [L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L148) `assign stat_reg [0] = '0;` |

`N_CTRL` = 6（RTL 用到 4 個）、`N_STAT` = 1（RTL 用到 1 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## `u_config_ram`（s_apb_ram）

[原始碼 L253](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L253)。參數：`R_CTRL = 512`、`R_WIDTH = 32`、`R_TOTL = 2**ADDR_SW_ROCE`（= 4096）。

APB 可讀寫的 RAM：512 字 × 32 bit，APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。

| 埠 | 接到 |
|---|---|
| `i_addr` | `w_cfg_ram_addr` |
| `o_rd_data` | `cfg_ram_data` |
| `o_rd_data_valid` | `cfg_ram_rd_valid` |
| `i_wr_data` | `cfg_ram_wrdata` |
| `i_wr_en` | `cfg_ram_wr_en` |
| `i_rd_en` | `cfg_ram_rd_en` |

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_1000` | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | `dp_pkt_top` | 0x40 / VP（最多 32 個） | 13 |
| `0x0200_0300` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) | `dp_pkt_top` | 0x1_0000 / host（HOST_IF_INST 個） | 7 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0000_1000` | `DP_QP` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | [23:0] dest QP（CoE：[5:0] channel）、[24] 1722B、[31:25] line 長度 log2 |
| `0x0000_1004` | `DP_RKEY` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | RETH R_Key |
| `0x0000_1008` | `DP_PAGE_LSB` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | [31:7] buffer 起點（page） |
| `0x0000_100C` | `DP_PAGE_MSB` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | [0] 起點 page bit 25、[31:1] VA[63:33] |
| `0x0000_1010` | `DP_PAGE_INC` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | buffer 間距（page） |
| `0x0000_1014` | `DP_MAX_BUFF` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | [27:16] 起始 / [11:0] 結束 buffer 指標 |
| `0x0000_1018` | `DP_BUFFER_LENGTH` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | frame byte 數 |
| `0x0000_1020` | `DP_HOST_MAC_LOW` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | host MAC [31:0] |
| `0x0000_1024` | `DP_HOST_MAC_HIGH` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | host MAC [47:32] |
| `0x0000_1028` | `DP_HOST_IP` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | host IPv4 |
| `0x0000_102C` | `DP_HOST_UDP_PORT` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | [15:0] UDP 埠、[16] md_disable |
| `0x0000_1034` | `DP_VLAN` | RW |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | [15:0] TCI、[16] 插入 VLAN |
| `0x0000_103C` | `PSN` | RW* |  | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | FSM 回寫目前 PSN |
| `0x0200_0300` | [`dp_pkt_scratch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L235) | RW | `0x00000000` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) |  |
| `0x0200_0304` | [`dp_pkt_len`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L236) | RW | `0x000005CE` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) |  |
| `0x0200_0308` | [`dp_pkt_dev_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L237) | RW | `0x00003000` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) |  |
| `0x0200_030C` | [`dp_pkt_vip_mask`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L238) | RW | `0x00000000` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) |  |
| `0x0200_0310` | [`dp_pkt_crc_xor`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L239) | RW | `0x00000000` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) |  |
| `0x0200_0314` | [`dp_pkt_1722B`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L240) | RW | `0x00000000` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) |  |
| `0x0200_0380` | [`dp_pkt_stat`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L242) | RO |  | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) |  |
