# `tx_stream_buffer`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › **暫存器**

APB 位址與欄位，取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

## 區塊

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0120_0000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | `tx_stream_buffer` | 0x1_0000 / SENSOR_TX_IF_INST | 8 |

## 暫存器

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0120_0000` | `ctrl` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | [0] 輸出啟用、[1] pause、[2] 程式化門檻、[4] 統計 reset、[8] 除錯清空 |
| `0x0120_0004` | `sw_almost_full_thresh` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) |  |
| `0x0120_0008` | `sw_almost_empty_thresh` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) |  |
| `0x0120_000C` | `host_pause_mapping` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | 哪些 host 埠送 PAUSE |
| `0x0120_0010` | `pause_quanta` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | [15:0] |
| `0x0120_0080` | `high_watermark` | RO |  | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) |  |
| `0x0120_0084` | `low_watermark` | RO |  | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) |  |
| `0x0120_0088` | `status` | RO |  | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | [1] overflow、[0] underflow |
