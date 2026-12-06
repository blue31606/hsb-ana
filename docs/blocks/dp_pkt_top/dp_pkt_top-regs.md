# `dp_pkt_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **暫存器**

## 概要

`dp_pkt_top` 的 APB 暫存器：`u_reg_map`（s_apb_reg）、`u_config_ram`（s_apb_ram）。基底：`0x00001000`（Data Plane 設定 RAM（APB RAM 0））、`0x02000300`（Dataplane Packetizer）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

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

### 兩種配置

每個虛擬埠（VP）一段 16 word（`0x40` byte），VP `n` 的位址 = 基底 + `n × 0x40`，最多 32 個 VP（`R_CTRL = 512` word）；下表都是 VP 0。同一段 16 word 有**兩種配置**，由參數 `BUFFER_4K_REG` 決定（[dp_pkt_top.sv#L269–L297](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L269-L297)）：

- **4K 模式**（`BUFFER_4K_REG = 1`，**`HOLOLINK_top` 用的就是這個**，[HOLOLINK_top.sv#L1561](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1561)）：host buffer 是一個等間距的環——第 `n` 個 buffer 的起點 = `PAGE_LSB/MSB` + `n × PAGE_INC`，`n` 從 `MAX_BUFF` 的起始指標數到結束指標再繞回；指標 12 bit，所以最多 4096（4K）個 buffer。
- **非 4K 模式**（`BUFFER_4K_REG = 0`，RTL 的預設值；RTL 註解 L221–L236 寫的是這個配置）：最多 4 個 buffer，各自一個起點位址（word 2–5），用 `roce_buf_mask` 的 4 個 bit 選哪些啟用，依序輪流。

位址單位：buffer 起點、間距與狀態 RAM 的 `vaddr` 都以 **page = 128 byte**（`NUM_PAD_BITS = 7`）為單位；送出的 RETH 位址 = `vaddr << 7`，再接上 `PAGE_MSB[31:1]` 當 VA[63:33]。

### 4K 模式（HOLOLINK_top 使用）

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `0x00001000` | `0x000` | `DP_QP` | [23:0]<br/>[24]<br/>[31:25] | 目的 QP（CoE 時 [5:0] 是 channel）<br/>1722B 模式（`sensor_is_1722b`）<br/>`threshold_idx`：line 長度的 log2（byte），決定何時標 line end |
| `0x00001004` | `0x004` | `DP_RKEY` | [31:0] | RETH 的 R_Key |
| `0x00001008` | `0x008` | `DP_PAGE_LSB` | [31:7] | buffer 0 起點的 byte 位址 [31:7]（= page 編號的低 25 bit） |
| `0x0000100C` | `0x00C` | `DP_PAGE_MSB` | [0]<br/>[31:1] | 起點 page 編號的 bit 25<br/>RETH 位址的 VA[63:33]（固定高位） |
| `0x00001010` | `0x010` | `DP_PAGE_INC` | [25:0] | 相鄰 buffer 的間距（page）；1722B 時不用 |
| `0x00001014` | `0x014` | `DP_MAX_BUFF` | [27:16]<br/>[11:0] | 起始 buffer 指標<br/>結束 buffer 指標（到了繞回起始） |
| `0x00001018` | `0x018` | `DP_BUFFER_LENGTH` | [31:0] | 一個 frame 的 byte 數（也用來判斷 frame 最後一包） |
| `0x0000101C` | `0x01C` | （未用） |  |  |
| `0x00001020` | `0x020` | `DP_HOST_MAC_LOW` | [31:0] | host MAC [31:0] |
| `0x00001024` | `0x024` | `DP_HOST_MAC_HIGH` | [15:0] | host MAC [47:32] |
| `0x00001028` | `0x028` | `DP_HOST_IP` | [31:0] | host IPv4 位址 |
| `0x0000102C` | `0x02C` | `DP_HOST_UDP_PORT` | [15:0]<br/>[16] | host UDP 埠<br/>`md_disable`：不送 metadata 封包（單包模式） |
| `0x00001030` | `0x030` | （未用） |  |  |
| `0x00001034` | `0x034` | `DP_VLAN` | [16:0] | 直接當 `tuser` 送往 `eth_pkt`：[15:0] VLAN TCI、[16] 插入 VLAN tag |
| `0x00001038` | `0x038` | （未用） |  |  |
| `0x0000103C` | `0x03C` | `PSN` | [23:0] | 目前 PSN；header FSM 每送一包回寫（host 可讀，寫入會被覆蓋） |

### 非 4K 模式（BUFFER_4K_REG = 0）

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `0x00001000` | `0x000` | `roce_dest_qp` | [23:0]<br/>[24]<br/>[31:25] | 目的 QP<br/>1722B 模式<br/>`threshold_idx`（line 長度 log2） |
| `0x00001004` | `0x004` | `roce_rkey` | [31:0] | RETH 的 R_Key |
| `0x00001008` | `0x008` | `roce_buf_start[0]` | [25:0] | buffer 0 起點（page） |
| `0x0000100C` | `0x00C` | `roce_buf_start[1]` | [25:0] | buffer 1 起點（page） |
| `0x00001010` | `0x010` | `roce_buf_start[2]` | [25:0] | buffer 2 起點（page） |
| `0x00001014` | `0x014` | `roce_buf_start[3]` | [25:0] | buffer 3 起點（page）；FSM 依目前 `buf_ptr[1:0]` 只讀其中一個 |
| `0x00001018` | `0x018` | `roce_buf_len` | [31:0] | 一個 frame 的 byte 數 |
| `0x0000101C` | `0x01C` | `roce_buf_mask` | [3:0] | 4 個 buffer 的致能；送完一個 frame 換到下一個致能的 buffer |
| `0x00001020` | `0x020` | `host_mac_lo` | [31:0] | host MAC [31:0] |
| `0x00001024` | `0x024` | `host_mac_hi` | [15:0] | host MAC [47:32] |
| `0x00001028` | `0x028` | `host_ip_addr` | [31:0] | host IPv4 位址 |
| `0x0000102C` | `0x02C` | `host_udp_port` | [15:0]<br/>[16] | host UDP 埠<br/>`md_disable` |
| `0x00001030` | `0x030` | `roce_buf_fixed_msb` | [31:1] | RETH 位址的 VA[63:33] |
| `0x00001034` | `0x034` | VLAN | [15:4]<br/>[3]<br/>[2:0] | VLAN ID<br/>插入 VLAN<br/>PCP（重排成 `tuser = {[3], [2:0], 0, [15:4]}`） |
| `0x00001038` | `0x038` | （保留） |  |  |
| `0x0000103C` | `0x03C` | `PSN` | [23:0] | 目前 PSN（FSM 回寫） |

### FSM 讀取順序

header FSM 從 `cfg_ram_addr[3:0]` = 0 開始逐拍加一，經上面的對照轉成實際的 word。RAM 讀出晚一拍，所以第 k 步收到的是第 k−1 步位址的資料。一個 frame 的第一包讀完全部，中間封包只讀前 7 步（buffer 與長度相關的設定），MAC / IP / UDP / VLAN 改用 Eth RAM 的快取。

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `步 0→1` |  | `DP_BUFFER_LENGTH`（0x18） | 4K／非 4K 相同 | → `roce_buf_len` |
| `步 1→2` |  | 4K：`DP_PAGE_INC`（0x10）<br/>非 4K：`roce_dest_qp`（0x00） |  | → `roce_buf_inc`<br/>→ `roce_dest_qp`・1722B・threshold |
| `步 2→3` |  | 4K：`DP_PAGE_LSB`（0x08）<br/>非 4K：`fixed_msb`（0x30） |  | → `roce_buf_start[24:0]`<br/>→ `roce_buf_fixed_msb` |
| `步 3→4` |  | 4K：`DP_PAGE_MSB`（0x0C）<br/>非 4K：`buf_start[buf_ptr]`（0x08–0x14） |  | → `roce_buf_start[25]`・`fixed_msb`<br/>→ `roce_buf_start` |
| `步 4→5` |  | 4K：`DP_QP`（0x00）<br/>非 4K：`roce_rkey`（0x04） |  | → QP・1722B・threshold<br/>→ `rkey` |
| `步 5→6` |  | 4K：`DP_RKEY`（0x04）<br/>非 4K：`roce_buf_mask`（0x1C） |  | → `rkey`<br/>→ `roce_buf_mask` |
| `步 6→7` |  | 4K：`DP_MAX_BUFF`（0x14）<br/>非 4K：`host_mac_lo`（0x20） |  | → 起始 / 結束指標<br/>→ MAC [31:0] |
| `步 7–B` |  | 其餘：IP、UDP、MAC、VLAN |  | 只在 frame 第一包讀 |

使用端的接線：

| 埠 | 接到 |
|---|---|
| `i_addr` | `w_cfg_ram_addr` |
| `o_rd_data` | `cfg_ram_data` |
| `o_rd_data_valid` | `cfg_ram_rd_valid` |
| `i_wr_data` | `cfg_ram_wrdata` |
| `i_wr_en` | `cfg_ram_wr_en` |
| `i_rd_en` | `cfg_ram_rd_en` |

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_1000` | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#設定-ram) | `dp_pkt_top` | 0x40 / VP（最多 32 個） | 13 |
| `0x0200_0300` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) | `dp_pkt_top` | 0x1_0000 / host（HOST_IF_INST 個） | 7 |
