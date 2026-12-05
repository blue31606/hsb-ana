# `ptp_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **暫存器**

[![暫存器](ptp_top-regs.svg)](ptp_top-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L202)。參數：`N_CTRL = ptp_nctrl`（= 9）、`N_STAT = ptp_nstat`（= 9）、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SYNC_CLK = SYNC_CLK`（= 0）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x04` | 控制（RW） | `ctrl_reg[ptp_ctrl]` | [L168](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L168) `assign dpll_cfg1_en = ctrl_reg[ptp_ctrl][0];`<br/>[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L169) `assign dpll_cfg2_en = ctrl_reg[ptp_ctrl][1];` |
| `0x08` | 控制（RW） | `ctrl_reg[ptp_ctrl_profile]` | [L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L175) `assign ptp_profile = ctrl_reg[ptp_ctrl_profile][1:0];` |
| `0x0C` | 控制（RW） | `ctrl_reg[ptp_ctrl_dly]` | [L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L171) `assign dly_asymm = ctrl_reg[ptp_ctrl_dly];` |
| `0x10` | 控制（RW） | `ctrl_reg[ptp_ctrl_dpll_cfg1]` | [L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L172) `assign dpll_cfg1 = ctrl_reg[ptp_ctrl_dpll_cfg1];` |
| `0x14` | 控制（RW） | `ctrl_reg[ptp_ctrl_dpll_cfg2]` | [L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L173) `assign dpll_cfg2 = ctrl_reg[ptp_ctrl_dpll_cfg2];` |
| `0x18` | 控制（RW） | `ctrl_reg[ptp_ctrl_avg_fact]` | [L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L174) `assign avg_fact = ctrl_reg[ptp_ctrl_avg_fact][1:0];` |
| `0x1C` | 控制（RW） | `ctrl_reg[ptp_ctrl_domain]` | [L176](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L176) `assign ptp_domain = ctrl_reg[ptp_ctrl_domain][7:0];` |
| `0x20` | 控制（RW） | `ctrl_reg[ptp_ctrl_pcp]` | [L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L177) `assign ptp_pcp = ctrl_reg[ptp_ctrl_pcp][2:0];` |
| `0x80` | 狀態（RO） | `stat_reg[ptp_sync_ts_0 - stat_ofst]` | [L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L184) `assign stat_reg[ptp_sync_ts_0 - stat_ofst] = sync_t1_ts[31:0];` |
| `0x84` | 狀態（RO） | `stat_reg[ptp_sync_cf_0 - stat_ofst]` | [L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L185) `assign stat_reg[ptp_sync_cf_0 - stat_ofst] = sync_cf_ns[31:0];` |
| `0x88` | 狀態（RO） | `stat_reg[ptp_sync_stat - stat_ofst]` | [L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L186) `assign stat_reg[ptp_sync_stat - stat_ofst] = {28'd0,first_dly_rx_dpll_en,first_sync_rx_dpl…` |
| `0x8C` | 狀態（RO） | `stat_reg[ptp_ofm       - stat_ofst]` | [L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L187) `assign stat_reg[ptp_ofm - stat_ofst] = { {32-W_OFM{ofm[W_OFM-1]}}, ofm[W_OFM-1:0]};` |
| `0x90` | 狀態（RO） | `stat_reg[ptp_mean_dly  - stat_ofst]` | [L188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L188) `assign stat_reg[ptp_mean_dly - stat_ofst] = { {32-W_DLY{mean_dly[W_DLY-1]}}, mean_dly[W_DL…` |
| `0x94` | 狀態（RO） | `stat_reg[ptp_inc       - stat_ofst]` | [L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L189) `assign stat_reg[ptp_inc - stat_ofst] = inc[31:0];` |
| `0x98` | 狀態（RO） | `stat_reg[ptp_fa_adj    - stat_ofst]` | [L190](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L190) `assign stat_reg[ptp_fa_adj - stat_ofst] = { {32-W_FA{fa_adj[W_FA-1]}}, fa_adj[W_FA-1:0]};` |
| `0x9C` | 狀態（RO） | `stat_reg[ptp_dly_cf_0  - stat_ofst]` | [L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L191) `assign stat_reg[ptp_dly_cf_0 - stat_ofst] = dly_cf_ns[31:0];` |
| `0xA0` | 狀態（RO） | `stat_reg[ptp_ip_dly_asymm - stat_ofst]` | [L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L192) `assign stat_reg[ptp_ip_dly_asymm - stat_ofst] = ip_dly_asymm;` |

`N_CTRL` = 9（RTL 用到 8 個）、`N_STAT` = 9（RTL 用到 9 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_0100` | [PTP Register](../ptp_top/README.md#暫存器) | `ptp_top` | - | 18 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0000_0100` | [`ptp_scratch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L126) | RW | `0x00000000` | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0104` | [`ptp_ctrl`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L127) | RW | `0x00000003` | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0108` | [`ptp_ctrl_profile`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L128) | RW | `0x00000000` | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_010C` | [`ptp_ctrl_dly`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L129) | RW | `0x00000038` | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0110` | [`ptp_ctrl_dpll_cfg1`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L130) | RW | `0x00000002` | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0114` | [`ptp_ctrl_dpll_cfg2`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L131) | RW | `0x00000002` | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0118` | [`ptp_ctrl_avg_fact`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L132) | RW | `0x00000003` | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_011C` | [`ptp_ctrl_domain`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L133) | RW | `0x00000000` | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0120` | [`ptp_ctrl_pcp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L134) | RW | `0x00000000` | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0180` | [`ptp_sync_ts_0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L136) | RO |  | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0184` | [`ptp_sync_cf_0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L137) | RO |  | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0188` | [`ptp_sync_stat`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L138) | RO |  | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_018C` | [`ptp_ofm`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L139) | RO |  | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0190` | [`ptp_mean_dly`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L140) | RO |  | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0194` | [`ptp_inc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L141) | RO |  | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_0198` | [`ptp_fa_adj`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L142) | RO |  | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_019C` | [`ptp_dly_cf_0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L143) | RO |  | [PTP Register](../ptp_top/README.md#暫存器) |  |
| `0x0000_01A0` | [`ptp_ip_dly_asymm`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L144) | RO |  | [PTP Register](../ptp_top/README.md#暫存器) |  |
