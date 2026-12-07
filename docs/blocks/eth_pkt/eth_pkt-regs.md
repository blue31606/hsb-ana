# `eth_pkt`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](README.md) › **暫存器**

## 概要

`eth_pkt` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x02000100`（Ethernet Packet）。每個 instance 一節：暫存器列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與它控制或反映的邏輯），RAM 列內容配置。
## 圖

[![暫存器](eth_pkt-regs.svg)](eth_pkt-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

**位址對照表**：基底 `0x02000100`（Ethernet Packet）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x02000100` | `0x00` | `eth_pkt_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000104` | `0x04` | `eth_pkt_ctrl` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000108` | `0x08` | `eth_pkt_hp_cnt` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000180` | `0x80` | `eth_pkt_stat` | RO |  | [31:0] | `stat_reg[eth_pkt_stat-stat_ofst]` ← `'{default:0}` |  |

**`N_CTRL` = 3（RTL 用到 0 個）、`N_STAT` = 1（RTL 用到 1 個）。** 表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

**取自[暫存器總表](../system/registers.md)。** 多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0200_0100` | [Ethernet Packet](../eth_pkt/README.md#暫存器) | `eth_pkt` | 0x1_0000 / host（HOST_IF_INST 個） | 4 |
