# `ctrl_bus_evt_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › [`ctrl_bus_evt_fsm`](ctrl_bus_evt_fsm.md) › **暫存器**

## 概要

`ctrl_bus_evt_fsm` 的 APB 暫存器：`u_config_ram`（s_apb_ram）。基底：`0x00002000`（事件序列 RAM（APB RAM 1））。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](ctrl_bus_evt_fsm-regs.svg)](ctrl_bus_evt_fsm-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_config_ram`（s_apb_ram）

[原始碼 L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L79)。參數：`R_CTRL = 1024`、`R_WIDTH = 32`、`R_TOTL = 2**12`（= 4096）。

APB 可讀寫的 RAM：1024 字 × 32 bit，APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。基底 `0x00002000`（事件序列 RAM（APB RAM 1））。

### 位址對照表

前 32 word 是每個事件的程式起點，其餘放程式本體（`R_CTRL = 1024` word）。程式格式與各指令的行為見 [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md) 的序列器說明。

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `0x00002000` | `0x000` | 事件 0 的程式起點 | [31:0] | 程式第一個 word 的 byte 位址（FSM 用 `>> 2` 當 word index） |
| `0x00002004` | `0x004` | 事件 1 的程式起點 | [31:0] | 同上 |
| `…` |  | … |  |  |
| `0x0000207C` | `0x07C` | 事件 31 的程式起點 | [31:0] | 同上 |
| `0x00002080–0x00002FFC` |  | 程式本體 |  | 自由配置，從起點開始依序排列 |
| `程式：第 1 word` |  | cmd word | [2k+1:2k] | 第 k 條指令的 opcode：`00` POLL、`01` WRITE、`10` READ、`11` NOP（實際行為同讀取比對）；16 條用完再讀下一個 cmd word |
| `程式：每條指令` |  | APB 位址 | [31:0] | `0xFFFF_FFFF` 表示程式結束 |
|  |  | 資料 | [31:0] | WRITE 的寫入值；POLL 的比對值；READ 時這格被寫回讀到的值 |
|  |  | 遮罩（只有 POLL） | [31:0] | POLL 重複讀，直到 `讀值 & 遮罩 == 比對值` |

使用端的接線：

| 埠 | 接到 |
|---|---|
| `i_addr` | `ram_addr[9:0]` |
| `o_rd_data` | `ram_data` |
| `o_rd_data_valid` | `ram_data_valid` |
| `i_wr_data` | `ram_wr_data` |
| `i_wr_en` | `ram_wr_en` |
| `i_rd_en` | `ram_rd_en` |

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_2000` | [事件序列 RAM（APB RAM 1）](../rx_ls_parser/ctrl_bus_evt_int.md#序列器apb-時脈) | `ctrl_bus_evt_fsm` | 1024 word | 1 |
