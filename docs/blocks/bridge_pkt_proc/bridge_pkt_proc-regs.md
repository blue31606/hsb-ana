# `bridge_pkt_proc`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`bridge_pkt_proc`](README.md) › **暫存器**

## 概要

`bridge_pkt_proc` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x06000000`（Bridge（BRIDGE_IF_INST））。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](bridge_pkt_proc-regs.svg)](bridge_pkt_proc-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

[原始碼 L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L117)。參數：`N_CTRL = bridge_nctrl`（= 5）、`N_STAT = bridge_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x06000000`（Bridge（BRIDGE_IF_INST））。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x06000000` | `0x00` | `broadcast_ports` | RW | `0x00000000` | [j] | `ctrl_reg[0]` → [`will_rec[i][NUM_SENSOR+j]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L461) | [NUM_HOST-1:0] 廣播 / PTP 埠 |
| `0x06000004` | `0x04` | `host0_fwd_mask` | RW | `0x00000000` |  | （RTL 沒有用到） | index 2h+1：host h 可轉送的 host 埠 |
| `0x06000008` | `0x08` | `host0_sub_mask` | RW | `0x00000000` |  | （RTL 沒有用到） | index 2h+2：host h 訂閱的 SIF 埠 |
| `0x06000080` | `0x80` | `bridge_stat` | RO |  | [31:0] | `stat_reg[bridge_stat-stat_ofst]` ← [`'{default:0}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L110) |  |

`N_CTRL` = 5（RTL 用到 3 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0600_0000` | [Bridge（BRIDGE_IF_INST）](../bridge_pkt_proc/README.md#暫存器) | `bridge_pkt_proc` | - | 3 |
