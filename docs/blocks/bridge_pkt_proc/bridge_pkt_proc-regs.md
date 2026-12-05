# `bridge_pkt_proc`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`bridge_pkt_proc`](README.md) › **暫存器**

APB 位址與欄位，取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

## 區塊

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0600_0000` | [Bridge（BRIDGE_IF_INST）](../bridge_pkt_proc/README.md#暫存器) | `bridge_pkt_proc` | - | 3 |

## 暫存器

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0600_0000` | `broadcast_ports` | RW | `0x00000000` | [Bridge（BRIDGE_IF_INST）](../bridge_pkt_proc/README.md#暫存器) | [NUM_HOST-1:0] 廣播 / PTP 埠 |
| `0x0600_0004` | `host0_fwd_mask` | RW | `0x00000000` | [Bridge（BRIDGE_IF_INST）](../bridge_pkt_proc/README.md#暫存器) | index 2h+1：host h 可轉送的 host 埠 |
| `0x0600_0008` | `host0_sub_mask` | RW | `0x00000000` | [Bridge（BRIDGE_IF_INST）](../bridge_pkt_proc/README.md#暫存器) | index 2h+2：host h 訂閱的 SIF 埠 |
