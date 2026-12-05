# `ctrl_bus_evt_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › [`ctrl_bus_evt_fsm`](ctrl_bus_evt_fsm.md) › **暫存器**

[![暫存器](ctrl_bus_evt_fsm-regs.svg)](ctrl_bus_evt_fsm-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_config_ram`（s_apb_ram）

[原始碼 L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L79)。參數：`R_CTRL = 1024`、`R_WIDTH = 32`、`R_TOTL = 2**12`（= 4096）。

APB 可讀寫的 RAM：1024 字 × 32 bit，APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。

| 埠 | 接到 |
|---|---|
| `i_addr` | `ram_addr[9:0]` |
| `o_rd_data` | `ram_data` |
| `o_rd_data_valid` | `ram_data_valid` |
| `i_wr_data` | `ram_wr_data` |
| `i_wr_en` | `ram_wr_en` |
| `i_rd_en` | `ram_rd_en` |

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_2000` | [事件序列 RAM（APB RAM 1）](../rx_ls_parser/ctrl_bus_evt_int.md#2-序列器apb-時脈) | `ctrl_bus_evt_fsm` | 1024 word | 1 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0000_2000` | `程式 / 資料` | RW |  | [事件序列 RAM（APB RAM 1）](../rx_ls_parser/ctrl_bus_evt_int.md#2-序列器apb-時脈) | 每個事件一段序列：POLL / WRITE / READ / NOP；READ 結果寫回 RAM |
