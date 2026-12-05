# `bridge_pkt_proc`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`bridge_pkt_proc`](README.md) › **暫存器**

[![暫存器](bridge_pkt_proc-regs.svg)](bridge_pkt_proc-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L117)。參數：`N_CTRL = bridge_nctrl`（= 5）、`N_STAT = bridge_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x00` | 控制（RW） | `ctrl_reg[0]` | [L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L256) `(ctrl_reg[0][i] ) ? i_dest_info[i] :`<br/>[L461](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L461) `assign will_rec[i][NUM_SENSOR+j] = (ctrl_reg[0][j] && is_ptp[i]) #124;#124; (ctrl_reg[(j*2)+2][i] …` |
| `?` | 控制（RW） | `ctrl_reg[(i*2)+1]` | [L412](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L412) `assign will_rec[i+NUM_SENSOR][NUM_SENSOR+:NUM_HOST] = (dest_port[i][NUM_SENSOR+:NUM_HOST] …` |
| `?` | 控制（RW） | `ctrl_reg[(j*2)+2]` | [L461](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L461) `assign will_rec[i][NUM_SENSOR+j] = (ctrl_reg[0][j] && is_ptp[i]) #124;#124; (ctrl_reg[(j*2)+2][i] …` |
| `0x80` | 狀態（RO） | `stat_reg[bridge_stat-stat_ofst]` | [L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L110) `assign stat_reg[bridge_stat-stat_ofst] = '{default:0};` |

`N_CTRL` = 5（RTL 用到 3 個）、`N_STAT` = 1（RTL 用到 1 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0600_0000` | [Bridge（BRIDGE_IF_INST）](../bridge_pkt_proc/README.md#暫存器) | `bridge_pkt_proc` | - | 3 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0600_0000` | `broadcast_ports` | RW | `0x00000000` | [Bridge（BRIDGE_IF_INST）](../bridge_pkt_proc/README.md#暫存器) | [NUM_HOST-1:0] 廣播 / PTP 埠 |
| `0x0600_0004` | `host0_fwd_mask` | RW | `0x00000000` | [Bridge（BRIDGE_IF_INST）](../bridge_pkt_proc/README.md#暫存器) | index 2h+1：host h 可轉送的 host 埠 |
| `0x0600_0008` | `host0_sub_mask` | RW | `0x00000000` | [Bridge（BRIDGE_IF_INST）](../bridge_pkt_proc/README.md#暫存器) | index 2h+2：host h 訂閱的 SIF 埠 |
