# `glb_ctrl_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`glb_ctrl_top`](README.md) › **暫存器**

## 概要

`glb_ctrl_top` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x00000000`（Global Register）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](glb_ctrl_top-regs.svg)](glb_ctrl_top-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

[原始碼 L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L86)。參數：`N_CTRL = glb_nctrl`（= 19）、`N_STAT = glb_nstat_with_uuid`（= 4）、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x00000000`（Global Register）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x00000000` | `0x00` | `glb_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x00000004` | `0x04` | `hsb_ctrl_0` | RW | `0x00000000` | [31:0] | `ctrl_reg[hsb_ctrl_0]` → [`o_hsb_ctrl[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L99) |  |
| `0x00000008` | `0x08` | `hsb_ctrl_1` | RW | `0x00000000` | [31:0] | `ctrl_reg[hsb_ctrl_1]` → [`o_hsb_ctrl[63:32]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L99) |  |
| `0x0000000C` | `0x0C` | `gpio_o_0` | RW | 板級 `GPIO_RESET_VALUE`（S10 `0x0000000F`，其他 0） | [31:0] | `ctrl_reg[gpio_o_0]` → [`gpio_o[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L105) | gpio out 31:0 |
| `0x00000010` | `0x10` | `gpio_o_1` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_o_1]` → [`gpio_o[63:32]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L105) | gpio out 63:32 |
| `0x00000014` | `0x14` | `gpio_o_2` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_o_2]` → [`gpio_o[95:64]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L104) | gpio out 95:64 |
| `0x00000018` | `0x18` | `gpio_o_3` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_o_3]` → [`gpio_o[127:96]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L104) | gpio out 127:96 |
| `0x0000001C` | `0x1C` | `gpio_o_4` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_o_4]` → [`gpio_o[159:128]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L103) | gpio out 159:128 |
| `0x00000020` | `0x20` | `gpio_o_5` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_o_5]` → [`gpio_o[191:160]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L103) | gpio out 191:160 |
| `0x00000024` | `0x24` | `gpio_o_6` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_o_6]` → [`gpio_o[223:192]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) | gpio out 223:192 |
| `0x00000028` | `0x28` | `gpio_o_7` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_o_7]` → [`gpio_o[255:224]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) | gpio out 255:224 |
| `0x0000002C` | `0x2C` | `gpio_t_0` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_t_0]` → [`gpio_t[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L112) | gpio tri 31:0 |
| `0x00000030` | `0x30` | `gpio_t_1` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_t_1]` → [`gpio_t[63:32]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L112) | gpio tri 63:32 |
| `0x00000034` | `0x34` | `gpio_t_2` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_t_2]` → [`gpio_t[95:64]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L111) | gpio tri 95:64 |
| `0x00000038` | `0x38` | `gpio_t_3` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_t_3]` → [`gpio_t[127:96]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L111) | gpio tri 127:96 |
| `0x0000003C` | `0x3C` | `gpio_t_4` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_t_4]` → [`gpio_t[159:128]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L110) | gpio tri 159:128 |
| `0x00000040` | `0x40` | `gpio_t_5` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_t_5]` → [`gpio_t[191:160]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L110) | gpio tri 191:160 |
| `0x00000044` | `0x44` | `gpio_t_6` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_t_6]` → [`gpio_t[223:192]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) | gpio tri 223:192 |
| `0x00000048` | `0x48` | `gpio_t_7` | RW | `0x00000000` | [31:0] | `ctrl_reg[gpio_t_7]` → [`gpio_t[255:224]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) | gpio tri 255:224 |
| `0x00000080` | `0x80` | `hsb_ver` | RO |  | [31:0] | `stat_reg[hsb_ver -stat_ofst]` ← [`i_hsb_ver`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L66) | hsb_ip version |
| `0x00000084` | `0x84` | `hsb_date` | RO |  | [31:0] | `stat_reg[hsb_date-stat_ofst]` ← [`i_hsb_date`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L67) | hsb_ip date |
| `0x00000088` | `0x88` | `hsb_stat` | RO |  | [31:0] | `stat_reg[hsb_stat-stat_ofst]` ← [`i_hsb_stat`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L68) | dev_ver external |
| `0x0000008C` | `0x8C` | `gpio_i_0` | RO |  | [31:0] | `stat_reg[gpio_i_0-stat_ofst]` ← [`gpio_i[ 31: 0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L71) | gpio in 31:0 |
| `0x00000090` | `0x90` | `gpio_i_1` | RO |  | [31:0] | `stat_reg[gpio_i_1-stat_ofst]` ← [`gpio_i[ 63: 32]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L72) | gpio in 63:32 |
| `0x00000094` | `0x94` | `gpio_i_2` | RO |  | [31:0] | `stat_reg[gpio_i_2-stat_ofst]` ← [`gpio_i[ 95: 64]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L73) | gpio in 95:64 |
| `0x00000098` | `0x98` | `gpio_i_3` | RO |  | [31:0] | `stat_reg[gpio_i_3-stat_ofst]` ← [`gpio_i[127: 96]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L74) | gpio in 127:96 |
| `0x0000009C` | `0x9C` | `gpio_i_4` | RO |  | [31:0] | `stat_reg[gpio_i_4-stat_ofst]` ← [`gpio_i[159:128]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L75) | gpio in 159:128 |
| `0x000000A0` | `0xA0` | `gpio_i_5` | RO |  | [31:0] | `stat_reg[gpio_i_5-stat_ofst]` ← [`gpio_i[191:160]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L76) | gpio in 191:160 |
| `0x000000A4` | `0xA4` | `gpio_i_6` | RO |  | [31:0] | `stat_reg[gpio_i_6-stat_ofst]` ← [`gpio_i[223:192]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L77) | gpio in 223:192 |
| `0x000000A8` | `0xA8` | `gpio_i_7` | RO |  | [31:0] | `stat_reg[gpio_i_7-stat_ofst]` ← [`gpio_i[255:224]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L78) | gpio in 255:224 |
| `0x000000AC` | `0xAC` | `uuid_0` | RO |  | [31:0] | `stat_reg[uuid_0-stat_ofst]` ← [`UUID_VAL[ 31: 0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L116) |  |
| `0x000000B0` | `0xB0` | `uuid_1` | RO |  | [31:0] | `stat_reg[uuid_1-stat_ofst]` ← [`UUID_VAL[ 63: 32]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L117) |  |
| `0x000000B4` | `0xB4` | `uuid_2` | RO |  | [31:0] | `stat_reg[uuid_2-stat_ofst]` ← [`UUID_VAL[ 95: 64]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L118) |  |
| `0x000000B8` | `0xB8` | `uuid_3` | RO |  | [31:0] | `stat_reg[uuid_3-stat_ofst]` ← [`UUID_VAL[127: 96]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L119) |  |

`N_CTRL` = 19（RTL 用到 18 個）、`N_STAT` = 4（RTL 用到 15 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_0000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) | `glb_ctrl_top` | - | 30 |
