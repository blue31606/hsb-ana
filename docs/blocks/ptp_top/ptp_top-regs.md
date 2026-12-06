# `ptp_top`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **暫存器**

## 概要

`ptp_top` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x00000100`（PTP Register）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](ptp_top-regs.svg)](ptp_top-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

[原始碼 L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L202)。參數：`N_CTRL = ptp_nctrl`（= 9）、`N_STAT = ptp_nstat`（= 9）、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x00000100`（PTP Register）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x00000100` | `0x00` | `ptp_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x00000104` | `0x04` | `ptp_ctrl` | RW | `0x00000003` | [0] | `ctrl_reg[ptp_ctrl]` → [`dpll_cfg1_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L168) |  |
|  |  |  |  |  | [1] | `ctrl_reg[ptp_ctrl]` → [`dpll_cfg2_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L169) |  |
| `0x00000108` | `0x08` | `ptp_ctrl_profile` | RW | `0x00000000` | [1:0] | `ctrl_reg[ptp_ctrl_profile]` → [`ptp_profile`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L175) |  |
| `0x0000010C` | `0x0C` | `ptp_ctrl_dly` | RW | `0x00000038` | [31:0] | `ctrl_reg[ptp_ctrl_dly]` → [`dly_asymm`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L171) |  |
| `0x00000110` | `0x10` | `ptp_ctrl_dpll_cfg1` | RW | `0x00000002` | [31:0] | `ctrl_reg[ptp_ctrl_dpll_cfg1]` → [`dpll_cfg1`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L172) |  |
| `0x00000114` | `0x14` | `ptp_ctrl_dpll_cfg2` | RW | `0x00000002` | [31:0] | `ctrl_reg[ptp_ctrl_dpll_cfg2]` → [`dpll_cfg2`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L173) |  |
| `0x00000118` | `0x18` | `ptp_ctrl_avg_fact` | RW | `0x00000003` | [1:0] | `ctrl_reg[ptp_ctrl_avg_fact]` → [`avg_fact`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L174) |  |
| `0x0000011C` | `0x1C` | `ptp_ctrl_domain` | RW | `0x00000000` | [7:0] | `ctrl_reg[ptp_ctrl_domain]` → [`ptp_domain`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L176) |  |
| `0x00000120` | `0x20` | `ptp_ctrl_pcp` | RW | `0x00000000` | [2:0] | `ctrl_reg[ptp_ctrl_pcp]` → [`ptp_pcp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L177) |  |
| `0x00000180` | `0x80` | `ptp_sync_ts_0` | RO |  | [31:0] | `stat_reg[ptp_sync_ts_0 - stat_ofst]` ← [`sync_t1_ts[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L184) |  |
| `0x00000184` | `0x84` | `ptp_sync_cf_0` | RO |  | [31:0] | `stat_reg[ptp_sync_cf_0 - stat_ofst]` ← [`sync_cf_ns[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L185) |  |
| `0x00000188` | `0x88` | `ptp_sync_stat` | RO |  | [31:0] | `stat_reg[ptp_sync_stat - stat_ofst]` ← [`{28'd0,first_dly_rx_dpll_en,first_sync_rx_dpll_en,first_dly_`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L186) |  |
| `0x0000018C` | `0x8C` | `ptp_ofm` | RO |  | [31:0] | `stat_reg[ptp_ofm       - stat_ofst]` ← [`{ {32-W_OFM{ofm[W_OFM-1]}}, ofm[W_OFM-1:0]}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L187) |  |
| `0x00000190` | `0x90` | `ptp_mean_dly` | RO |  | [31:0] | `stat_reg[ptp_mean_dly  - stat_ofst]` ← [`{ {32-W_DLY{mean_dly[W_DLY-1]}}, mean_dly[W_DLY-1:0]}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L188) |  |
| `0x00000194` | `0x94` | `ptp_inc` | RO |  | [31:0] | `stat_reg[ptp_inc       - stat_ofst]` ← [`inc[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L189) |  |
| `0x00000198` | `0x98` | `ptp_fa_adj` | RO |  | [31:0] | `stat_reg[ptp_fa_adj    - stat_ofst]` ← [`{ {32-W_FA{fa_adj[W_FA-1]}}, fa_adj[W_FA-1:0]}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L190) |  |
| `0x0000019C` | `0x9C` | `ptp_dly_cf_0` | RO |  | [31:0] | `stat_reg[ptp_dly_cf_0  - stat_ofst]` ← [`dly_cf_ns[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L191) |  |
| `0x000001A0` | `0xA0` | `ptp_ip_dly_asymm` | RO |  | [31:0] | `stat_reg[ptp_ip_dly_asymm - stat_ofst]` ← [`ip_dly_asymm`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L192) |  |

`N_CTRL` = 9（RTL 用到 8 個）、`N_STAT` = 9（RTL 用到 9 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_0100` | [PTP Register](../ptp_top/README.md#暫存器) | `ptp_top` | - | 18 |
