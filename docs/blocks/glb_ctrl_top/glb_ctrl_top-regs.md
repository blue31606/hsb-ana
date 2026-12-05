# `glb_ctrl_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`glb_ctrl_top`](README.md) › **暫存器**

[![暫存器](glb_ctrl_top-regs.svg)](glb_ctrl_top-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L86)。參數：`N_CTRL = glb_nctrl`（= 19）、`N_STAT = glb_nstat_with_uuid`（= 4）、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SYNC_CLK = SYNC_CLK`（= 0）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x04` | 控制（RW） | `ctrl_reg[hsb_ctrl_0]` | [L99](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L99) `assign o_hsb_ctrl = {ctrl_reg[hsb_ctrl_1], ctrl_reg[hsb_ctrl_0]};` |
| `0x08` | 控制（RW） | `ctrl_reg[hsb_ctrl_1]` | [L99](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L99) `assign o_hsb_ctrl = {ctrl_reg[hsb_ctrl_1], ctrl_reg[hsb_ctrl_0]};` |
| `0x0C` | 控制（RW） | `ctrl_reg[gpio_o_0]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) `assign gpio_o = {ctrl_reg[gpio_o_7], ctrl_reg[gpio_o_6], ctrl_reg[gpio_o_5], ctrl_reg[gpio…` |
| `0x10` | 控制（RW） | `ctrl_reg[gpio_o_1]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) `assign gpio_o = {ctrl_reg[gpio_o_7], ctrl_reg[gpio_o_6], ctrl_reg[gpio_o_5], ctrl_reg[gpio…` |
| `0x14` | 控制（RW） | `ctrl_reg[gpio_o_2]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) `assign gpio_o = {ctrl_reg[gpio_o_7], ctrl_reg[gpio_o_6], ctrl_reg[gpio_o_5], ctrl_reg[gpio…` |
| `0x18` | 控制（RW） | `ctrl_reg[gpio_o_3]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) `assign gpio_o = {ctrl_reg[gpio_o_7], ctrl_reg[gpio_o_6], ctrl_reg[gpio_o_5], ctrl_reg[gpio…` |
| `0x1C` | 控制（RW） | `ctrl_reg[gpio_o_4]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) `assign gpio_o = {ctrl_reg[gpio_o_7], ctrl_reg[gpio_o_6], ctrl_reg[gpio_o_5], ctrl_reg[gpio…` |
| `0x20` | 控制（RW） | `ctrl_reg[gpio_o_5]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) `assign gpio_o = {ctrl_reg[gpio_o_7], ctrl_reg[gpio_o_6], ctrl_reg[gpio_o_5], ctrl_reg[gpio…` |
| `0x24` | 控制（RW） | `ctrl_reg[gpio_o_6]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) `assign gpio_o = {ctrl_reg[gpio_o_7], ctrl_reg[gpio_o_6], ctrl_reg[gpio_o_5], ctrl_reg[gpio…` |
| `0x28` | 控制（RW） | `ctrl_reg[gpio_o_7]` | [L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L102) `assign gpio_o = {ctrl_reg[gpio_o_7], ctrl_reg[gpio_o_6], ctrl_reg[gpio_o_5], ctrl_reg[gpio…` |
| `0x2C` | 控制（RW） | `ctrl_reg[gpio_t_0]` | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) `assign gpio_t = {ctrl_reg[gpio_t_7], ctrl_reg[gpio_t_6], ctrl_reg[gpio_t_5], ctrl_reg[gpio…` |
| `0x30` | 控制（RW） | `ctrl_reg[gpio_t_1]` | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) `assign gpio_t = {ctrl_reg[gpio_t_7], ctrl_reg[gpio_t_6], ctrl_reg[gpio_t_5], ctrl_reg[gpio…` |
| `0x34` | 控制（RW） | `ctrl_reg[gpio_t_2]` | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) `assign gpio_t = {ctrl_reg[gpio_t_7], ctrl_reg[gpio_t_6], ctrl_reg[gpio_t_5], ctrl_reg[gpio…` |
| `0x38` | 控制（RW） | `ctrl_reg[gpio_t_3]` | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) `assign gpio_t = {ctrl_reg[gpio_t_7], ctrl_reg[gpio_t_6], ctrl_reg[gpio_t_5], ctrl_reg[gpio…` |
| `0x3C` | 控制（RW） | `ctrl_reg[gpio_t_4]` | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) `assign gpio_t = {ctrl_reg[gpio_t_7], ctrl_reg[gpio_t_6], ctrl_reg[gpio_t_5], ctrl_reg[gpio…` |
| `0x40` | 控制（RW） | `ctrl_reg[gpio_t_5]` | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) `assign gpio_t = {ctrl_reg[gpio_t_7], ctrl_reg[gpio_t_6], ctrl_reg[gpio_t_5], ctrl_reg[gpio…` |
| `0x44` | 控制（RW） | `ctrl_reg[gpio_t_6]` | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) `assign gpio_t = {ctrl_reg[gpio_t_7], ctrl_reg[gpio_t_6], ctrl_reg[gpio_t_5], ctrl_reg[gpio…` |
| `0x48` | 控制（RW） | `ctrl_reg[gpio_t_7]` | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L109) `assign gpio_t = {ctrl_reg[gpio_t_7], ctrl_reg[gpio_t_6], ctrl_reg[gpio_t_5], ctrl_reg[gpio…` |
| `0x80` | 狀態（RO） | `stat_reg[hsb_ver -stat_ofst]` | [L66](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L66) `assign stat_reg[hsb_ver -stat_ofst] = i_hsb_ver;` |
| `0x84` | 狀態（RO） | `stat_reg[hsb_date-stat_ofst]` | [L67](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L67) `assign stat_reg[hsb_date-stat_ofst] = i_hsb_date;` |
| `0x88` | 狀態（RO） | `stat_reg[hsb_stat-stat_ofst]` | [L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L68) `assign stat_reg[hsb_stat-stat_ofst] = i_hsb_stat;` |
| `0x8C` | 狀態（RO） | `stat_reg[gpio_i_0-stat_ofst]` | [L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L71) `assign stat_reg[gpio_i_0-stat_ofst] = gpio_i[ 31: 0];` |
| `0x90` | 狀態（RO） | `stat_reg[gpio_i_1-stat_ofst]` | [L72](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L72) `assign stat_reg[gpio_i_1-stat_ofst] = gpio_i[ 63: 32];` |
| `0x94` | 狀態（RO） | `stat_reg[gpio_i_2-stat_ofst]` | [L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L73) `assign stat_reg[gpio_i_2-stat_ofst] = gpio_i[ 95: 64];` |
| `0x98` | 狀態（RO） | `stat_reg[gpio_i_3-stat_ofst]` | [L74](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L74) `assign stat_reg[gpio_i_3-stat_ofst] = gpio_i[127: 96];` |
| `0x9C` | 狀態（RO） | `stat_reg[gpio_i_4-stat_ofst]` | [L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L75) `assign stat_reg[gpio_i_4-stat_ofst] = gpio_i[159:128];` |
| `0xA0` | 狀態（RO） | `stat_reg[gpio_i_5-stat_ofst]` | [L76](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L76) `assign stat_reg[gpio_i_5-stat_ofst] = gpio_i[191:160];` |
| `0xA4` | 狀態（RO） | `stat_reg[gpio_i_6-stat_ofst]` | [L77](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L77) `assign stat_reg[gpio_i_6-stat_ofst] = gpio_i[223:192];` |
| `0xA8` | 狀態（RO） | `stat_reg[gpio_i_7-stat_ofst]` | [L78](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L78) `assign stat_reg[gpio_i_7-stat_ofst] = gpio_i[255:224];` |
| `0xAC` | 狀態（RO） | `stat_reg[uuid_0-stat_ofst]` | [L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L116) `assign stat_reg[uuid_0-stat_ofst] = UUID_VAL[ 31: 0];` |
| `0xB0` | 狀態（RO） | `stat_reg[uuid_1-stat_ofst]` | [L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L117) `assign stat_reg[uuid_1-stat_ofst] = UUID_VAL[ 63: 32];` |
| `0xB4` | 狀態（RO） | `stat_reg[uuid_2-stat_ofst]` | [L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L118) `assign stat_reg[uuid_2-stat_ofst] = UUID_VAL[ 95: 64];` |
| `0xB8` | 狀態（RO） | `stat_reg[uuid_3-stat_ofst]` | [L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L119) `assign stat_reg[uuid_3-stat_ofst] = UUID_VAL[127: 96];` |

`N_CTRL` = 19（RTL 用到 18 個）、`N_STAT` = 4（RTL 用到 15 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_0000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) | `glb_ctrl_top` | - | 30 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0000_0000` | [`glb_scratch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L87) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0004` | [`hsb_ctrl_0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L88) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0008` | [`hsb_ctrl_1`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L89) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_000C` | [`gpio_o_0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L90) | RW | 板級 `GPIO_RESET_VALUE`（S10 `0x0000000F`，其他 0） | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0010` | [`gpio_o_1`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L91) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0014` | [`gpio_o_2`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L92) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0018` | [`gpio_o_3`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L93) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_001C` | [`gpio_o_4`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L94) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0020` | [`gpio_o_5`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L95) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0024` | [`gpio_o_6`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L96) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0028` | [`gpio_o_7`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L97) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_002C` | [`gpio_t_0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L98) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0030` | [`gpio_t_1`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L99) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0034` | [`gpio_t_2`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L100) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0038` | [`gpio_t_3`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L101) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_003C` | [`gpio_t_4`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L102) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0040` | [`gpio_t_5`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L103) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0044` | [`gpio_t_6`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L104) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0048` | [`gpio_t_7`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L105) | RW | `0x00000000` | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0080` | [`hsb_ver`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L107) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0084` | [`hsb_date`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L108) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0088` | [`hsb_stat`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L109) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_008C` | [`gpio_i_0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L110) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0090` | [`gpio_i_1`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L111) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0094` | [`gpio_i_2`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L112) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_0098` | [`gpio_i_3`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L113) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_009C` | [`gpio_i_4`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L114) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_00A0` | [`gpio_i_5`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L115) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_00A4` | [`gpio_i_6`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L116) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
| `0x0000_00A8` | [`gpio_i_7`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L117) | RO |  | [Global Register](../glb_ctrl_top/README.md#glb_ctrl_top) |  |
