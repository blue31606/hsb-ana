# `ctrl_bus_evt_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › [`ctrl_bus_evt_fsm`](ctrl_bus_evt_fsm.md) › **暫存器**

APB 位址與欄位，取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

## 區塊

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_2000` | [事件序列 RAM（APB RAM 1）](../rx_ls_parser/ctrl_bus_evt_int.md#2-序列器apb-時脈) | `ctrl_bus_evt_fsm` | 1024 word | 1 |

## 暫存器

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0000_2000` | `程式 / 資料` | RW |  | [事件序列 RAM（APB RAM 1）](../rx_ls_parser/ctrl_bus_evt_int.md#2-序列器apb-時脈) | 每個事件一段序列：POLL / WRITE / READ / NOP；READ 結果寫回 RAM |
