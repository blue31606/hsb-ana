# `spi_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](README.md) › **暫存器**

APB 位址與欄位，取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

## 區塊

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | `spi_ctrl_fsm` | -（SPI_INST 條匯流排共用） | 7 |

## 暫存器

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0300_0000` | `ctrl` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [0] start |
| `0x0300_0004` | `bus_en` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | 選擇匯流排 |
| `0x0300_0008` | `len` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [15:0] 寫入 / [31:16] 讀取 byte 數 |
| `0x0300_000C` | `cfg` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [3:0] prescaler、[5:4] mode、[9:8] 資料線寬度 |
| `0x0300_0010` | `cmd` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [7:0] turnaround、[15:8] 命令 byte 數 |
| `0x0300_0080` | `status` | RO |  | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [0] busy、[1] 命令錯誤、[4] done |
| `0x0300_0100` | `data` | RW |  | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | 資料緩衝 |
