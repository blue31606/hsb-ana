# `ctrl_bus_evt_int`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › **暫存器**

[![暫存器](ctrl_bus_evt_int-regs.svg)](ctrl_bus_evt_int-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L110)。參數：`N_CTRL = ctrl_evt_nctrl`（= 13）、`N_STAT = ctrl_evt_nstat`（= 2）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x04` | 控制（RW） | `ctrl_reg[ctrl_evt_rising]` | [L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L146) `assign rising_mask = ctrl_reg[ctrl_evt_rising];` |
| `0x08` | 控制（RW） | `ctrl_reg[ctrl_evt_falling]` | [L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L145) `assign falling_mask = ctrl_reg[ctrl_evt_falling];` |
| `0x0C` | 控制（RW） | `ctrl_reg[ctrl_evt_clear]` | [L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L147) `assign clear_event_mask = ctrl_reg[ctrl_evt_clear];` |
| `0x10` | 控制（RW） | `ctrl_reg[ctrl_evt_host_mac_addr_lo]` | [L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L140) `assign o_host_mac_addr = {ctrl_reg[ctrl_evt_host_mac_addr_hi][15:0], ctrl_reg[ctrl_evt_hos…` |
| `0x14` | 控制（RW） | `ctrl_reg[ctrl_evt_host_mac_addr_hi]` | [L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L140) `assign o_host_mac_addr = {ctrl_reg[ctrl_evt_host_mac_addr_hi][15:0], ctrl_reg[ctrl_evt_hos…` |
| `0x18` | 控制（RW） | `ctrl_reg[ctrl_evt_host_ip_addr]` | [L141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L141) `assign o_host_ip_addr = ctrl_reg[ctrl_evt_host_ip_addr];` |
| `0x1C` | 控制（RW） | `ctrl_reg[ctrl_evt_host_udp_port]` | [L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L142) `assign o_host_udp_port = ctrl_reg[ctrl_evt_host_udp_port];` |
| `0x20` | 控制（RW） | `ctrl_reg[ctrl_evt_dev_udp_port]` | [L143](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L143) `assign o_dev_udp_port = ctrl_reg[ctrl_evt_dev_udp_port];` |
| `0x24` | 控制（RW） | `ctrl_reg[ctrl_evt_apb_interrupt_en]` | [L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L150) `assign apb_interrupt_en = ctrl_reg[ctrl_evt_apb_interrupt_en];` |
| `0x28` | 控制（RW） | `ctrl_reg[ctrl_evt_apb_timeout]` | [L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L148) `assign timeout = ctrl_reg[ctrl_evt_apb_timeout][23:0];` |
| `0x2C` | 控制（RW） | `ctrl_reg[ctrl_evt_sw_event]` | [L151](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L151) `assign sw_event = ctrl_reg[ctrl_evt_sw_event][0];` |
| `0x30` | 控制（RW） | `ctrl_reg[ctrl_evt_vlan]` | [L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L156) `assign vlan_en = ctrl_reg[ctrl_evt_vlan][16];`<br/>[L157](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L157) `assign vlan_tag = ctrl_reg[ctrl_evt_vlan][15:0];` |
| `0x80` | 狀態（RO） | `stat_reg[0]` | [L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L159) `assign stat_reg[0] = int_active[31:0];` |
| `0x84` | 狀態（RO） | `stat_reg[1]` | [L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L160) `assign stat_reg[1][W_EVENT_IDX-1:0] = evt_vec_timeout_sync;`<br/>[L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L161) `assign stat_reg[1][31:28] = {2'b0, fsm_timeout_sync, fsm_error_sync};`<br/>[L162](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L162) `assign stat_reg[1][27:5] = '0;` |

`N_CTRL` = 13（RTL 用到 12 個）、`N_STAT` = 2（RTL 用到 2 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_0200` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) | `ctrl_bus_evt_int` | - | 14 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0000_0200` | [`ctrl_evt_scratch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L212) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0204` | [`ctrl_evt_rising`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L213) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0208` | [`ctrl_evt_falling`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L214) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_020C` | [`ctrl_evt_clear`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L215) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0210` | [`ctrl_evt_host_mac_addr_lo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L216) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0214` | [`ctrl_evt_host_mac_addr_hi`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L217) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0218` | [`ctrl_evt_host_ip_addr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L218) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_021C` | [`ctrl_evt_host_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L219) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0220` | [`ctrl_evt_dev_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L220) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0224` | [`ctrl_evt_apb_interrupt_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L221) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0228` | [`ctrl_evt_apb_timeout`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L222) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_022C` | [`ctrl_evt_sw_event`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L223) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0230` | [`ctrl_evt_vlan`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L224) | RW | `0x00000000` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
| `0x0000_0280` | [`ctrl_evt_stat`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L226) | RO |  | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) |  |
