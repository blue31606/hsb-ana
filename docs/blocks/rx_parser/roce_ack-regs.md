# `roce_ack`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › [`roce_ack`](roce_ack.md) › **暫存器**

APB 位址與欄位，取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

## 區塊

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_3000` | [RoCE QP RAM（APB RAM 2）](../rx_parser/roce_ack.md) | `roce_ack` | - | 1 |

## 暫存器

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0000_3000` | `QP 資訊` | RW |  | [RoCE QP RAM（APB RAM 2）](../rx_parser/roce_ack.md) | SIF_TX_ROCE_RC_ENABLE 時使用；只有 host 0 的 RAM 回應讀取 |
