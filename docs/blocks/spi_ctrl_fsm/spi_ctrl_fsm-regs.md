# `spi_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](README.md) › **暫存器**

## 概要

`spi_ctrl_fsm` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x03000000`（SPI）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](spi_ctrl_fsm-regs.svg)](spi_ctrl_fsm-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

[原始碼 L53](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L53)。參數：`N_CTRL = 5`、`N_STAT = 1`、`W_OFST = w_ofst`（= 8）、`SAME_CLK = 1`。

**位址對照表**：基底 `0x03000000`（SPI）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x03000000` | `0x00` | `ctrl` | RW | `0x00000000` | [0] | `ctrl_reg[0]` → [`fsm_start`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L100) | [0] start |
| `0x03000004` | `0x04` | `bus_en` | RW | `0x00000000` | [$clog2(NUM_INST):0] | `ctrl_reg[1]` → [`reg_bus_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L101) | 選擇匯流排 |
| `0x03000008` | `0x08` | `len` | RW | `0x00000000` | [15:0] | `ctrl_reg[2]` → [`num_wr_bytes`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L102) | [15:0] 寫入 / [31:16] 讀取 byte 數 |
|  |  |  |  |  | [31:16] | `ctrl_reg[2]` → [`num_rd_bytes`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L103) |  |
| `0x0300000C` | `0x0C` | `cfg` | RW | `0x00000000` | [3:0] | `ctrl_reg[3]` → [`prescaler`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L104) | [3:0] prescaler、[5:4] mode、[9:8] 資料線寬度 |
|  |  |  |  |  | [5:4] | `ctrl_reg[3]` → [`spi_mode`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L105) |  |
|  |  |  |  |  | [9:8] | `ctrl_reg[3]` → [`spi_width`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L106) |  |
| `0x03000010` | `0x10` | `cmd` | RW | `0x00000000` | [7:0] | `ctrl_reg[4]` → [`turnaround_len`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L107) | [7:0] turnaround、[15:8] 命令 byte 數 |
|  |  |  |  |  | [15:8] | `ctrl_reg[4]` → [`num_cmd_bytes`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L108) |  |
| `0x03000080` | `0x80` | `status` | RO |  | [0] | `stat_reg[0]` ← [`o_busy`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L110) | [0] busy、[1] 命令錯誤、[4] done |
|  |  |  |  |  | [1] | `stat_reg[0]` ← [`cmd_err`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L111) |  |
|  |  |  |  |  | [4] | `stat_reg[0]` ← [`spi_done`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L112) |  |
| `0x03000100` | `0x100` | `data` | RW |  |  | （RTL 沒有用到） | 資料緩衝 |

`N_CTRL` = 5（RTL 用到 5 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0000` | [SPI](../spi_ctrl_fsm/README.md) | `spi_ctrl_fsm` | -（SPI_INST 條匯流排共用） | 7 |
