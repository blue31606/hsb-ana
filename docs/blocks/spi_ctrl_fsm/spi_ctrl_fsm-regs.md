# `spi_ctrl_fsm`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](README.md) › **暫存器**

[![暫存器](spi_ctrl_fsm-regs.svg)](spi_ctrl_fsm-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L53](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L53)。參數：`N_CTRL = 5`、`N_STAT = 1`、`W_OFST = w_ofst`（= 8）、`SAME_CLK = 1`。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x00` | 控制（RW） | `ctrl_reg[0]` | [L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L100) `assign fsm_start = ctrl_reg[0][0];` |
| `0x04` | 控制（RW） | `ctrl_reg[1]` | [L101](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L101) `assign reg_bus_en = ctrl_reg[1][$clog2(NUM_INST):0];` |
| `0x08` | 控制（RW） | `ctrl_reg[2]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L102) `assign num_wr_bytes = ctrl_reg[2][15:0];`<br/>[L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L103) `assign num_rd_bytes = ctrl_reg[2][31:16];` |
| `0x0C` | 控制（RW） | `ctrl_reg[3]` | [L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L104) `assign prescaler = ctrl_reg[3][3:0];`<br/>[L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L105) `assign spi_mode = ctrl_reg[3][5:4];`<br/>[L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L106) `assign spi_width = ((state == SPI_WRITE) #124;#124; (state == SPI_READ)) ? ctrl_reg[3][9:8] : 2'b0…` |
| `0x10` | 控制（RW） | `ctrl_reg[4]` | [L107](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L107) `assign turnaround_len = ctrl_reg[4][7:0];`<br/>[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L108) `assign num_cmd_bytes = ctrl_reg[4][15:8];` |
| `0x80` | 狀態（RO） | `stat_reg[0]` | [L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L110) `assign stat_reg[0][0] = o_busy;`<br/>[L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L111) `assign stat_reg[0][1] = cmd_err;`<br/>[L112](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L112) `assign stat_reg[0][4] = spi_done;` |

`N_CTRL` = 5（RTL 用到 5 個）、`N_STAT` = 1（RTL 用到 1 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0300_0000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | `spi_ctrl_fsm` | -（SPI_INST 條匯流排共用） | 7 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0300_0000` | `ctrl` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [0] start |
| `0x0300_0004` | `bus_en` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | 選擇匯流排 |
| `0x0300_0008` | `len` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [15:0] 寫入 / [31:16] 讀取 byte 數 |
| `0x0300_000C` | `cfg` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [3:0] prescaler、[5:4] mode、[9:8] 資料線寬度 |
| `0x0300_0010` | `cmd` | RW | `0x00000000` | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [7:0] turnaround、[15:8] 命令 byte 數 |
| `0x0300_0080` | `status` | RO |  | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | [0] busy、[1] 命令錯誤、[4] done |
| `0x0300_0100` | `data` | RW |  | [SPI](../spi_ctrl_fsm/README.md#spi--qspi) | 資料緩衝 |
