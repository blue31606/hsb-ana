# `ctrl_bus_evt_int`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › **暫存器**

## 概要

`ctrl_bus_evt_int` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x00000200`（Control Bus Event）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](ctrl_bus_evt_int-regs.svg)](ctrl_bus_evt_int-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

[原始碼 L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L110)。參數：`N_CTRL = ctrl_evt_nctrl`（= 13）、`N_STAT = ctrl_evt_nstat`（= 2）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x00000200`（Control Bus Event）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x00000200` | `0x00` | `ctrl_evt_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x00000204` | `0x04` | `ctrl_evt_rising` | RW | `0x00000000` | [31:0] | `ctrl_reg[ctrl_evt_rising]` → [`rising_mask`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L146) |  |
| `0x00000208` | `0x08` | `ctrl_evt_falling` | RW | `0x00000000` | [31:0] | `ctrl_reg[ctrl_evt_falling]` → [`falling_mask`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L145) |  |
| `0x0000020C` | `0x0C` | `ctrl_evt_clear` | RW | `0x00000000` | [31:0] | `ctrl_reg[ctrl_evt_clear]` → [`clear_event_mask`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L147) |  |
| `0x00000210` | `0x10` | `ctrl_evt_host_mac_addr_lo` | RW | `0x00000000` | [31:0] | `ctrl_reg[ctrl_evt_host_mac_addr_lo]` → [`o_host_mac_addr[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L140) |  |
| `0x00000214` | `0x14` | `ctrl_evt_host_mac_addr_hi` | RW | `0x00000000` | [15:0] | `ctrl_reg[ctrl_evt_host_mac_addr_hi]` → [`o_host_mac_addr[47:32]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L140) |  |
| `0x00000218` | `0x18` | `ctrl_evt_host_ip_addr` | RW | `0x00000000` | [31:0] | `ctrl_reg[ctrl_evt_host_ip_addr]` → [`o_host_ip_addr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L141) |  |
| `0x0000021C` | `0x1C` | `ctrl_evt_host_udp_port` | RW | `0x00000000` | [31:0] | `ctrl_reg[ctrl_evt_host_udp_port]` → [`o_host_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L142) |  |
| `0x00000220` | `0x20` | `ctrl_evt_dev_udp_port` | RW | `0x00000000` | [31:0] | `ctrl_reg[ctrl_evt_dev_udp_port]` → [`o_dev_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L143) |  |
| `0x00000224` | `0x24` | `ctrl_evt_apb_interrupt_en` | RW | `0x00000000` | [31:0] | `ctrl_reg[ctrl_evt_apb_interrupt_en]` → [`apb_interrupt_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L150) |  |
| `0x00000228` | `0x28` | `ctrl_evt_apb_timeout` | RW | `0x00000000` | [23:0] | `ctrl_reg[ctrl_evt_apb_timeout]` → [`timeout`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L148) |  |
| `0x0000022C` | `0x2C` | `ctrl_evt_sw_event` | RW | `0x00000000` | [0] | `ctrl_reg[ctrl_evt_sw_event]` → [`sw_event`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L151) |  |
| `0x00000230` | `0x30` | `ctrl_evt_vlan` | RW | `0x00000000` | [16] | `ctrl_reg[ctrl_evt_vlan]` → [`vlan_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L156) |  |
|  |  |  |  |  | [15:0] | `ctrl_reg[ctrl_evt_vlan]` → [`vlan_tag`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L157) |  |
| `0x00000280` | `0x80` | `ctrl_evt_stat` | RO |  | [31:0] | `stat_reg[0]` ← [`int_active[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L159) |  |
| `0x00000284` | `0x84` | `stat_reg[1]` | RO |  | [W_EVENT_IDX-1:0] | `stat_reg[1]` ← [`evt_vec_timeout_sync`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L160) |  |
|  |  |  |  |  | [31:28] | `stat_reg[1]` ← [`{2'b0, fsm_timeout_sync, fsm_error_sync}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L161) |  |
|  |  |  |  |  | [27:5] | `stat_reg[1]` ← [`'0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L162) |  |

`N_CTRL` = 13（RTL 用到 12 個）、`N_STAT` = 2（RTL 用到 2 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0000_0200` | [Control Bus Event](../rx_ls_parser/ctrl_bus_evt_int.md#暫存器) | `ctrl_bus_evt_int` | - | 14 |
