# `dp_pkt_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **暫存器**

[![暫存器](dp_pkt_top-regs.svg)](dp_pkt_top-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L131)。參數：`N_CTRL = dp_pkt_nctrl`（= 6）、`N_STAT = dp_pkt_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x02000300`（Dataplane Packetizer）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x02000300` | `0x00` | `dp_pkt_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000304` | `0x04` | `dp_pkt_len` | RW | `0x000005CE` | [7:0] | `ctrl_reg[dp_pkt_len]` → [`eth_pkt_len[i]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L146) |  |
| `0x02000308` | `0x08` | `dp_pkt_dev_udp_port` | RW | `0x00003000` | [15:0] | `ctrl_reg[dp_pkt_dev_udp_port]` → [`w_dev_udp_port[i]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L144) |  |
| `0x0200030C` | `0x0C` | `dp_pkt_vip_mask` | RW | `0x00000000` | [31:0] | `ctrl_reg[dp_pkt_vip_mask]` → [`vp_mask[i]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L145) |  |
| `0x02000310` | `0x10` | `dp_pkt_crc_xor` | RW | `0x00000000` | [31:0] | `ctrl_reg[dp_pkt_crc_xor]` → [`crc_xor[i]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L147) |  |
| `0x02000314` | `0x14` | `dp_pkt_1722B` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000380` | `0x80` | `dp_pkt_stat` | RO |  | [31:0] | `stat_reg[0]` ← [`'0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L148) |  |

`N_CTRL` = 6（RTL 用到 4 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## `u_config_ram`（s_apb_ram）

[原始碼 L253](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L253)。參數：`R_CTRL = 512`、`R_WIDTH = 32`、`R_TOTL = 2**ADDR_SW_ROCE`（= 4096）。

APB 可讀寫的 RAM：512 字 × 32 bit，APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。基底 `0x00001000`（Data Plane 設定 RAM（APB RAM 0））。

**位址對照表**：每個虛擬埠（VP）一段 `0x40` byte（16 word），VP `n` 的位址 = 基底 + `n × 0x40`；下表是 VP 0。最多 32 個 VP（`R_CTRL = 512` word）。欄位位置以 host 軟體 `data_channel.hpp` 為準，header FSM 每個封包讀一次。

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `0x00001000` | `0x000` | `DP_QP` | [23:0]<br/>[24]<br/>[31:25] | 目的 QP（CoE 時 [5:0] 是 channel）<br/>1722B 模式<br/>line 長度 log2 |
| `0x00001004` | `0x004` | `DP_RKEY` | [31:0] | RETH 的 R_Key |
| `0x00001008` | `0x008` | `DP_PAGE_LSB` | [31:7] | buffer 起點（以 page 為單位） |
| `0x0000100C` | `0x00C` | `DP_PAGE_MSB` | [0]<br/>[31:1] | 起點 page 的 bit 25<br/>虛擬位址 VA[63:33] |
| `0x00001010` | `0x010` | `DP_PAGE_INC` | [31:0] | 相鄰 buffer 的間距（page） |
| `0x00001014` | `0x014` | `DP_MAX_BUFF` | [27:16]<br/>[11:0] | 起始 buffer 指標<br/>結束 buffer 指標（到了繞回起始） |
| `0x00001018` | `0x018` | `DP_BUFFER_LENGTH` | [31:0] | 一個 frame 的 byte 數 |
| `0x0000101C` | `0x01C` | （未用） |  |  |
| `0x00001020` | `0x020` | `DP_HOST_MAC_LOW` | [31:0] | host MAC [31:0] |
| `0x00001024` | `0x024` | `DP_HOST_MAC_HIGH` | [15:0] | host MAC [47:32] |
| `0x00001028` | `0x028` | `DP_HOST_IP` | [31:0] | host IPv4 位址 |
| `0x0000102C` | `0x02C` | `DP_HOST_UDP_PORT` | [15:0]<br/>[16] | host UDP 埠<br/>`md_disable`：不附 metadata |
| `0x00001030` | `0x030` | （未用） |  |  |
| `0x00001034` | `0x034` | `DP_VLAN` | [15:0]<br/>[16] | VLAN TCI<br/>插入 VLAN tag |
| `0x00001038` | `0x038` | （未用） |  |  |
| `0x0000103C` | `0x03C` | `PSN` | [23:0] | 目前 PSN；header FSM 每送一包回寫（host 可讀，寫入會被覆蓋） |

使用端的接線：

| 埠 | 接到 |
|---|---|
| `i_addr` | `w_cfg_ram_addr` |
| `o_rd_data` | `cfg_ram_data` |
| `o_rd_data_valid` | `cfg_ram_rd_valid` |
| `i_wr_data` | `cfg_ram_wrdata` |
| `i_wr_en` | `cfg_ram_wr_en` |
| `i_rd_en` | `cfg_ram_rd_en` |

## 在暫存器總表中的位置

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_1000` | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | `dp_pkt_top` | 0x40 / VP（最多 32 個） | 13 |
| `0x0200_0300` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) | `dp_pkt_top` | 0x1_0000 / host（HOST_IF_INST 個） | 7 |
