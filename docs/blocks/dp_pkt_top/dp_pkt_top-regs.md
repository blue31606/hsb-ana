# `dp_pkt_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **暫存器**

APB 位址與欄位，取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

## 區塊

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_1000` | [Data Plane 設定 RAM（APB RAM 0）](../dp_pkt_top/README.md#4-設定-ram) | `dp_pkt_top` | 0x40 / VP（最多 32 個） | 13 |
| `0x0200_0300` | [Dataplane Packetizer](../dp_pkt_top/README.md#暫存器) | `dp_pkt_top` | 0x1_0000 / host（HOST_IF_INST 個） | 7 |

## 暫存器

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
