# 暫存器與 RAM 對照總表

[← top view](../README.md)

所有 APB 暫存器區塊（`s_apb_reg`）與 APB RAM（`s_apb_ram`）的位址對照，依基底位址排列，每一段就是各模組暫存器頁的位址對照表：暫存器逐欄位列出位元與它在 RTL 中接到的訊號，RAM 列出內部配置。由 `tools/gen_blocks.py` 從 RTL 與[暫存器總表](registers.md)產生。

- 只要絕對位址與名稱的平面清單，看[暫存器總表](registers.md)。
- 多實例的區塊列實例 0 的位址；「—」表示這個區塊不在總表中，只列區塊內偏移（基底由上層 `apb_switch` 決定）。
- Data Plane 設定 RAM 有 4K / 非 4K 兩種配置，`HOLOLINK_top` 使用 4K 模式。

## 總覽

| 基底 | 模組 | 暫存器 / RAM | 區塊 | 頁面 |
|---|---|---|---|---|
| `0x00000000` | [`glb_ctrl_top`](#glb_ctrl_top) | `u_reg_map`（s_apb_reg） | Global Register | [glb_ctrl_top-regs.md](../glb_ctrl_top/glb_ctrl_top-regs.md) |
| `0x00000100` | [`ptp_top`](#ptp_top) | `u_reg_map`（s_apb_reg） | PTP Register | [ptp_top-regs.md](../ptp_top/ptp_top-regs.md) |
| `0x00000200` | [`ctrl_bus_evt_int`](#ctrl_bus_evt_int) | `u_reg_map`（s_apb_reg） | Control Bus Event | [ctrl_bus_evt_int-regs.md](../rx_ls_parser/ctrl_bus_evt_int-regs.md) |
| `0x00000300` | [`ecb_rdwr_ctrl`](#ecb_rdwr_ctrl) | `u_reg_map`（s_apb_reg） | ECB | [ecb_rdwr_ctrl-regs.md](../rx_ls_parser/ecb_rdwr_ctrl-regs.md) |
| `0x00001000`<br/>`0x02000300` | [`dp_pkt_top`](#dp_pkt_top) | `u_reg_map`（s_apb_reg）、`u_config_ram`（s_apb_ram） | Data Plane 設定 RAM（APB RAM 0）<br/>Dataplane Packetizer | [dp_pkt_top-regs.md](../dp_pkt_top/dp_pkt_top-regs.md) |
| `0x00002000` | [`ctrl_bus_evt_fsm`](#ctrl_bus_evt_fsm) | `u_config_ram`（s_apb_ram） | 事件序列 RAM（APB RAM 1） | [ctrl_bus_evt_fsm-regs.md](../rx_ls_parser/ctrl_bus_evt_fsm-regs.md) |
| `0x00003000` | [`roce_ack`](#roce_ack) | `u_host_qp_ram`（s_apb_ram） | RoCE QP RAM（APB RAM 2） | [roce_ack-regs.md](../rx_parser/roce_ack-regs.md) |
| `0x01000000` | [`packetizer_top`](#packetizer_top) | `u_reg_map`（s_apb_reg） | Packetizer Register | [packetizer_top-regs.md](../packetizer_top/packetizer_top-regs.md) |
| `0x01000100` | [`data_gen`](#data_gen) | `u_s_data_gen_apb_reg`（s_apb_reg） | Sensor RX Data Generator | [data_gen-regs.md](../data_gen/data_gen-regs.md) |
| `0x01200000` | [`tx_stream_buffer`](#tx_stream_buffer) | `u_sensor_tx_data_regs`（s_apb_reg） | SIF TX（tx_stream_buffer） | [tx_stream_buffer-regs.md](../tx_stream_buffer/tx_stream_buffer-regs.md) |
| `0x02000000` | [`rx_parser`](#rx_parser) | `u_reg_map`（s_apb_reg） | Instruction Decoder Registers | [rx_parser-regs.md](../rx_parser/rx_parser-regs.md) |
| `0x02000100` | [`eth_pkt`](#eth_pkt) | `u_reg_map`（s_apb_reg） | Ethernet Packet | [eth_pkt-regs.md](../eth_pkt/eth_pkt-regs.md) |
| `0x03000000` | [`spi_ctrl_fsm`](#spi_ctrl_fsm) | `u_reg_map`（s_apb_reg） | SPI | [spi_ctrl_fsm-regs.md](../spi_ctrl_fsm/spi_ctrl_fsm-regs.md) |
| `0x03000200` | [`i2c_ctrl_fsm`](#i2c_ctrl_fsm) | `u_reg_map`（s_apb_reg） | I2C | [i2c_ctrl_fsm-regs.md](../i2c_ctrl_fsm/i2c_ctrl_fsm-regs.md) |
| `0x03000400` | [`uart_ctrl_fsm`](#uart_ctrl_fsm) | `u_reg_map`（s_apb_reg） | UART | [uart_ctrl_fsm-regs.md](../uart_ctrl_fsm/uart_ctrl_fsm-regs.md) |
| `0x06000000` | [`bridge_pkt_proc`](#bridge_pkt_proc) | `u_reg_map`（s_apb_reg） | Bridge（BRIDGE_IF_INST） | [bridge_pkt_proc-regs.md](../bridge_pkt_proc/bridge_pkt_proc-regs.md) |

## glb_ctrl_top

頁面：[`glb_ctrl_top/glb_ctrl_top-regs.md`](../glb_ctrl_top/glb_ctrl_top-regs.md)，原始碼 [`fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv)。

### `u_reg_map`（s_apb_reg）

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


## ptp_top

頁面：[`ptp_top/ptp_top-regs.md`](../ptp_top/ptp_top-regs.md)，原始碼 [`fpga/nv_hsb_ip/ptp/ptp_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv)。

### `u_reg_map`（s_apb_reg）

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


## ctrl_bus_evt_int

頁面：[`rx_ls_parser/ctrl_bus_evt_int-regs.md`](../rx_ls_parser/ctrl_bus_evt_int-regs.md)，原始碼 [`fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv)。

### `u_reg_map`（s_apb_reg）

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


## ecb_rdwr_ctrl

頁面：[`rx_ls_parser/ecb_rdwr_ctrl-regs.md`](../rx_ls_parser/ecb_rdwr_ctrl-regs.md)，原始碼 [`fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv)。

### `u_reg_map`（s_apb_reg）

[原始碼 L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L80)。參數：`N_CTRL = ecb_nctrl`（= 6）、`N_STAT = ecb_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x00000300`（ECB）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x00000300` | `0x00` | `ecb_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x00000304` | `0x04` | `ecb_addr_lsb` | RW | `0x00000000` | [31:0] | `ctrl_reg[ecb_addr_lsb]` → [`roce_vaddr[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L93) | ⚠️ 原始碼註解寫 `0x0008` |
| `0x00000308` | `0x08` | `ecb_addr_msb` | RW | `0x00000000` | [31:0] | `ctrl_reg[ecb_addr_msb]` → [`roce_vaddr[63:32]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L93) | ⚠️ 原始碼註解寫 `0x0004` |
| `0x0000030C` | `0x0C` | `ecb_rkey` | RW | `0x00000000` | [31:0] | `ctrl_reg[ecb_rkey]` → [`roce_rkey`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L94) |  |
| `0x00000310` | `0x10` | `ecb_pkey` | RW | `0x00000000` | [15:0] | `ctrl_reg[ecb_pkey]` → [`roce_pkey`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L95) |  |
| `0x00000314` | `0x14` | `ecb_dest_qp` | RW | `0x00000000` | [23:0] | `ctrl_reg[ecb_dest_qp]` → [`roce_dest_qp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L96) |  |
| `0x00000380` | `0x80` | `ecb_stat` | RO |  | [31:0] | `stat_reg[ecb_stat-stat_ofst]` ← [`'{default:0}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L68) |  |

`N_CTRL` = 6（RTL 用到 5 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。


## dp_pkt_top

頁面：[`dp_pkt_top/dp_pkt_top-regs.md`](../dp_pkt_top/dp_pkt_top-regs.md)，原始碼 [`fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv)。

### `u_reg_map`（s_apb_reg）

[原始碼 L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L131)。參數：`N_CTRL = dp_pkt_nctrl`（= 6）、`N_STAT = dp_pkt_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x02000300`（Dataplane Packetizer）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x02000300` | `0x00` | `dp_pkt_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000304` | `0x04` | `dp_pkt_len` | RW | `0x000005CE` | [7:0] | `ctrl_reg[dp_pkt_len]` → [`eth_pkt_len[i]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L146) |  |
| `0x02000308` | `0x08` | `dp_pkt_dev_udp_port` | RW | `0x00003000` | [15:0] | `ctrl_reg[dp_pkt_dev_udp_port]` → [`w_dev_udp_port[i]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L144) |  |
| `0x0200030C` | `0x0C` | `dp_pkt_vip_mask` | RW | `0x00000000` | [31:0] | `ctrl_reg[dp_pkt_vip_mask]` → [`vp_mask[i]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L145) |  |
| `0x02000310` | `0x10` | `dp_pkt_crc_xor` | RW | `0x00000000` | [31:0] | `ctrl_reg[dp_pkt_crc_xor]` → [`crc_xor[i]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L147) |  |
| `0x02000314` | `0x14` | `dp_pkt_1722B` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000380` | `0x80` | `dp_pkt_stat` | RO |  | [31:0] | `stat_reg[0]` ← [`'0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L148) |  |

`N_CTRL` = 6（RTL 用到 4 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

### `u_config_ram`（s_apb_ram）

[原始碼 L253](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L253)。參數：`R_CTRL = 512`、`R_WIDTH = 32`、`R_TOTL = 2**ADDR_SW_ROCE`（= 4096）。

APB 可讀寫的 RAM：512 字 × 32 bit，APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。基底 `0x00001000`（Data Plane 設定 RAM（APB RAM 0））。

#### 兩種配置

每個虛擬埠（VP）一段 16 word（`0x40` byte），VP `n` 的位址 = 基底 + `n × 0x40`，最多 32 個 VP（`R_CTRL = 512` word）；下表都是 VP 0。同一段 16 word 有**兩種配置**，由參數 `BUFFER_4K_REG` 決定（[dp_pkt_top.sv#L269–L297](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L269-L297)）：

- **4K 模式**（`BUFFER_4K_REG = 1`，**`HOLOLINK_top` 用的就是這個**，[HOLOLINK_top.sv#L1561](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1561)）：host buffer 是一個等間距的環——第 `n` 個 buffer 的起點 = `PAGE_LSB/MSB` + `n × PAGE_INC`，`n` 從 `MAX_BUFF` 的起始指標數到結束指標再繞回；指標 12 bit，所以最多 4096（4K）個 buffer。
- **非 4K 模式**（`BUFFER_4K_REG = 0`，RTL 的預設值；RTL 註解 L221–L236 寫的是這個配置）：最多 4 個 buffer，各自一個起點位址（word 2–5），用 `roce_buf_mask` 的 4 個 bit 選哪些啟用，依序輪流。

位址單位：buffer 起點、間距與狀態 RAM 的 `vaddr` 都以 **page = 128 byte**（`NUM_PAD_BITS = 7`）為單位；送出的 RETH 位址 = `vaddr << 7`，再接上 `PAGE_MSB[31:1]` 當 VA[63:33]。host 軟體（`data_channel.hpp`）以 4K 模式的配置寫入。

#### 4K 模式（HOLOLINK_top 使用）

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `0x00001000` | `0x000` | `DP_QP` | [23:0]<br/>[24]<br/>[31:25] | 目的 QP（CoE 時 [5:0] 是 channel）<br/>1722B 模式（`sensor_is_1722b`）<br/>`threshold_idx`：line 長度的 log2（byte），決定何時標 line end |
| `0x00001004` | `0x004` | `DP_RKEY` | [31:0] | RETH 的 R_Key |
| `0x00001008` | `0x008` | `DP_PAGE_LSB` | [31:7] | buffer 0 起點的 byte 位址 [31:7]（= page 編號的低 25 bit） |
| `0x0000100C` | `0x00C` | `DP_PAGE_MSB` | [0]<br/>[31:1] | 起點 page 編號的 bit 25<br/>RETH 位址的 VA[63:33]（固定高位） |
| `0x00001010` | `0x010` | `DP_PAGE_INC` | [25:0] | 相鄰 buffer 的間距（page）；1722B 時不用 |
| `0x00001014` | `0x014` | `DP_MAX_BUFF` | [27:16]<br/>[11:0] | 起始 buffer 指標<br/>結束 buffer 指標（到了繞回起始） |
| `0x00001018` | `0x018` | `DP_BUFFER_LENGTH` | [31:0] | 一個 frame 的 byte 數（也用來判斷 frame 最後一包） |
| `0x0000101C` | `0x01C` | （未用） |  |  |
| `0x00001020` | `0x020` | `DP_HOST_MAC_LOW` | [31:0] | host MAC [31:0] |
| `0x00001024` | `0x024` | `DP_HOST_MAC_HIGH` | [15:0] | host MAC [47:32] |
| `0x00001028` | `0x028` | `DP_HOST_IP` | [31:0] | host IPv4 位址 |
| `0x0000102C` | `0x02C` | `DP_HOST_UDP_PORT` | [15:0]<br/>[16] | host UDP 埠<br/>`md_disable`：不送 metadata 封包（單包模式） |
| `0x00001030` | `0x030` | （未用） |  |  |
| `0x00001034` | `0x034` | `DP_VLAN` | [16:0] | 直接當 `tuser` 送往 `eth_pkt`：[15:0] VLAN TCI、[16] 插入 VLAN tag |
| `0x00001038` | `0x038` | （未用） |  |  |
| `0x0000103C` | `0x03C` | `PSN` | [23:0] | 目前 PSN；header FSM 每送一包回寫（host 可讀，寫入會被覆蓋） |

#### 非 4K 模式（BUFFER_4K_REG = 0）

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `0x00001000` | `0x000` | `roce_dest_qp` | [23:0]<br/>[24]<br/>[31:25] | 目的 QP<br/>1722B 模式<br/>`threshold_idx`（line 長度 log2） |
| `0x00001004` | `0x004` | `roce_rkey` | [31:0] | RETH 的 R_Key |
| `0x00001008` | `0x008` | `roce_buf_start[0]` | [25:0] | buffer 0 起點（page） |
| `0x0000100C` | `0x00C` | `roce_buf_start[1]` | [25:0] | buffer 1 起點（page） |
| `0x00001010` | `0x010` | `roce_buf_start[2]` | [25:0] | buffer 2 起點（page） |
| `0x00001014` | `0x014` | `roce_buf_start[3]` | [25:0] | buffer 3 起點（page）；FSM 依目前 `buf_ptr[1:0]` 只讀其中一個 |
| `0x00001018` | `0x018` | `roce_buf_len` | [31:0] | 一個 frame 的 byte 數 |
| `0x0000101C` | `0x01C` | `roce_buf_mask` | [3:0] | 4 個 buffer 的致能；送完一個 frame 換到下一個致能的 buffer |
| `0x00001020` | `0x020` | `host_mac_lo` | [31:0] | host MAC [31:0] |
| `0x00001024` | `0x024` | `host_mac_hi` | [15:0] | host MAC [47:32] |
| `0x00001028` | `0x028` | `host_ip_addr` | [31:0] | host IPv4 位址 |
| `0x0000102C` | `0x02C` | `host_udp_port` | [15:0]<br/>[16] | host UDP 埠<br/>`md_disable` |
| `0x00001030` | `0x030` | `roce_buf_fixed_msb` | [31:1] | RETH 位址的 VA[63:33] |
| `0x00001034` | `0x034` | VLAN | [15:4]<br/>[3]<br/>[2:0] | VLAN ID<br/>插入 VLAN<br/>PCP（重排成 `tuser = {[3], [2:0], 0, [15:4]}`） |
| `0x00001038` | `0x038` | （保留） |  |  |
| `0x0000103C` | `0x03C` | `PSN` | [23:0] | 目前 PSN（FSM 回寫） |

#### FSM 讀取順序

header FSM 從 `cfg_ram_addr[3:0]` = 0 開始逐拍加一，經上面的對照轉成實際的 word。RAM 讀出晚一拍，所以第 k 步收到的是第 k−1 步位址的資料。一個 frame 的第一包讀完全部，中間封包只讀前 7 步（buffer 與長度相關的設定），MAC / IP / UDP / VLAN 改用 Eth RAM 的快取。

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `步 0→1` |  | `DP_BUFFER_LENGTH`（0x18） | 4K／非 4K 相同 | → `roce_buf_len` |
| `步 1→2` |  | 4K：`DP_PAGE_INC`（0x10）<br/>非 4K：`roce_dest_qp`（0x00） |  | → `roce_buf_inc`<br/>→ `roce_dest_qp`・1722B・threshold |
| `步 2→3` |  | 4K：`DP_PAGE_LSB`（0x08）<br/>非 4K：`fixed_msb`（0x30） |  | → `roce_buf_start[24:0]`<br/>→ `roce_buf_fixed_msb` |
| `步 3→4` |  | 4K：`DP_PAGE_MSB`（0x0C）<br/>非 4K：`buf_start[buf_ptr]`（0x08–0x14） |  | → `roce_buf_start[25]`・`fixed_msb`<br/>→ `roce_buf_start` |
| `步 4→5` |  | 4K：`DP_QP`（0x00）<br/>非 4K：`roce_rkey`（0x04） |  | → QP・1722B・threshold<br/>→ `rkey` |
| `步 5→6` |  | 4K：`DP_RKEY`（0x04）<br/>非 4K：`roce_buf_mask`（0x1C） |  | → `rkey`<br/>→ `roce_buf_mask` |
| `步 6→7` |  | 4K：`DP_MAX_BUFF`（0x14）<br/>非 4K：`host_mac_lo`（0x20） |  | → 起始 / 結束指標<br/>→ MAC [31:0] |
| `步 7–B` |  | 其餘：IP、UDP、MAC、VLAN |  | 只在 frame 第一包讀 |

使用端的接線：

| 埠 | 接到 |
|---|---|
| `i_addr` | `w_cfg_ram_addr` |
| `o_rd_data` | `cfg_ram_data` |
| `o_rd_data_valid` | `cfg_ram_rd_valid` |
| `i_wr_data` | `cfg_ram_wrdata` |
| `i_wr_en` | `cfg_ram_wr_en` |
| `i_rd_en` | `cfg_ram_rd_en` |


## ctrl_bus_evt_fsm

頁面：[`rx_ls_parser/ctrl_bus_evt_fsm-regs.md`](../rx_ls_parser/ctrl_bus_evt_fsm-regs.md)，原始碼 [`fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv)。

### `u_config_ram`（s_apb_ram）

[原始碼 L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L79)。參數：`R_CTRL = 1024`、`R_WIDTH = 32`、`R_TOTL = 2**12`（= 4096）。

APB 可讀寫的 RAM：1024 字 × 32 bit，APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。基底 `0x00002000`（事件序列 RAM（APB RAM 1））。

#### 位址對照表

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


## roce_ack

頁面：[`rx_parser/roce_ack-regs.md`](../rx_parser/roce_ack-regs.md)，原始碼 [`fpga/nv_hsb_ip/roce/roce_ack.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv)。

### `u_host_qp_ram`（s_apb_ram）

[原始碼 L553](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L553)。參數：`R_CTRL = 2`、`R_WIDTH = 32`、`R_TOTL = 2*4`（= 8）。

APB 可讀寫的 RAM：2 字 × 32 bit，APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。基底 `0x00003000`（RoCE QP RAM（APB RAM 2））。

#### 位址對照表

固定只有 2 word（`R_CTRL = 2`），以 SIF TX 編號的最低位讀取，所以 SIF TX 2、3 會讀到 0、1 的內容（見 TX-10）。只有 host 埠 0 的 RAM 回應 APB 讀取。

| 位址 | 偏移 | 內容 | 位元 | 說明 |
|---|---|---|---|---|
| `0x00003000` | `0x000` | SIF TX 0（以及 2） | [23:0]<br/>[28:24] | host 端 QP（ACK / NAK 的目的 QP）<br/>RNR NAK 的 RNR timer |
| `0x00003004` | `0x004` | SIF TX 1（以及 3） | [23:0]<br/>[28:24] | 同上 |

使用端的接線：

| 埠 | 接到 |
|---|---|
| `i_addr` | `host_qp_addr` |
| `o_rd_data` | `host_qp_data` |
| `o_rd_data_valid` | `host_qp_rd_valid` |
| `i_wr_data` | `'0` |
| `i_wr_en` | `'0` |
| `i_rd_en` | `host_qp_rd_en` |


## packetizer_top

頁面：[`packetizer_top/packetizer_top-regs.md`](../packetizer_top/packetizer_top-regs.md)，原始碼 [`fpga/nv_hsb_ip/packetizer/packetizer_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv)。

### `u_reg_map`（s_apb_reg）

[原始碼 L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L90)。參數：`N_CTRL = pack_nctrl`（= 4）、`N_STAT = pack_nstat`（= 2）、`W_OFST = w_ofst`（= 8）。

**位址對照表**：基底 `0x01000000`（Packetizer Register）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x01000000` | `0x00` | `pack_scratch` | RW | `0x00000000` | [7:0] | `ctrl_reg[pack_scratch]` → [`static_pattern_index`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L138) |  |
| `0x01000004` | `0x04` | `pack_ram_addr` | RW | `0x00000000` | [15:0] | `ctrl_reg[pack_ram_addr]` → [`wr_addr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L128) |  |
| `0x01000008` | `0x08` | `pack_ram_data` | RW | `0x00000000` | [31:0] | `ctrl_reg[pack_ram_data]` → [`wr_data`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L129) |  |
| `0x0100000C` | `0x0C` | `pack_ctrl` | RW | `0x00000000` | [15:0] | `ctrl_reg[pack_ctrl]` → [`reg_ld_arr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L130) |  |
|  |  |  |  |  | [16] | `ctrl_reg[pack_ctrl]` → [`pad_enable`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L131) |  |
|  |  |  |  |  | [17] | `ctrl_reg[pack_ctrl]` → [`duplicate`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L132) |  |
| `0x01000080` | `0x80` | `pack_tvalid_cnt` | RO |  | [31:0] | `stat_reg[pack_tvalid_cnt-stat_ofst]` ← [`{'0,sif_tvalid_cnt}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L83) |  |
| `0x01000084` | `0x84` | `pack_psn_cnt` | RO |  | [31:0] | `stat_reg[pack_psn_cnt-stat_ofst]` ← [`{'0,sif_psn}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L84) |  |

`N_CTRL` = 4（RTL 用到 4 個）、`N_STAT` = 2（RTL 用到 2 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。


## data_gen

頁面：[`data_gen/data_gen-regs.md`](../data_gen/data_gen-regs.md)，原始碼 [`fpga/nv_hsb_ip/data_gen/data_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv)。

### `u_s_data_gen_apb_reg`（s_apb_reg）

[原始碼 L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L105)。參數：`N_CTRL = sen_rx_data_gen_nctrl`（= 10）、`N_STAT = sen_rx_data_gen_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`R_CTRL = 48`。

**位址對照表**：基底 `0x01000100`（Sensor RX Data Generator）。控制字從偏移 0x00 起，狀態字從 0xC0 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x01000100` | `0x00` | `sen_rx_data_gen_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x01000104` | `0x04` | `sen_rx_data_gen_ena` | RW | `0x00000000` | [0] | `ctrl_reg[sen_rx_data_gen_ena]` → [`data_gen_ena`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L86) |  |
|  |  |  |  |  | [1] | `ctrl_reg[sen_rx_data_gen_ena]` → [`cont_mode`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L87) |  |
| `0x01000108` | `0x08` | `sen_rx_data_gen_mode` | RW | `0x00000000` | [1:0] | `ctrl_reg[sen_rx_data_gen_mode]` → [`prbs_mode`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L88) |  |
|  |  |  |  |  | [1:0] | `ctrl_reg[sen_rx_data_gen_mode]` → [`cnt_mode`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L89) |  |
| `0x0100010C` | `0x0C` | `sen_rx_data_gen_size` | RW | `0x00000000` | [31:0] | `ctrl_reg[sen_rx_data_gen_size]` → [`data_gen_size`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L90) |  |
| `0x01000110` | `0x10` | `sen_rx_data_gen_output_rate` | RW | `0x00000000` | [15:0] | `ctrl_reg[sen_rx_data_gen_output_rate]` → [`output_div`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L91) |  |
| `0x01000114` | `0x14` | `sen_rx_data_gen_pps_sync` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x01000124` | `0x24` | `sen_rx_prbs_seed` | RW | `0x00000000` | [31:0] | `ctrl_reg[sen_rx_prbs_seed]` → [`prbs_seed`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L93) |  |

`N_CTRL` = 10（RTL 用到 5 個）、`N_STAT` = 1（RTL 用到 0 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。


## tx_stream_buffer

頁面：[`tx_stream_buffer/tx_stream_buffer-regs.md`](../tx_stream_buffer/tx_stream_buffer-regs.md)，原始碼 [`fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv)。

### `u_sensor_tx_data_regs`（s_apb_reg）

[原始碼 L121](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L121)。參數：`N_CTRL = N_CTRL_REG`（= 5）、`N_STAT = N_STAT_REG`（= 3）。

**位址對照表**：基底 `0x01200000`（SIF TX（tx_stream_buffer））。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x01200000` | `0x00` | `ctrl` | RW | `0x00000000` | [0] | `ctrl_reg[0]` → [`tx_data_output_ena`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L184) | [0] 輸出啟用、[1] pause、[2] 程式化門檻、[4] 統計 reset、[8] 除錯清空 |
|  |  |  |  |  | [1] | `ctrl_reg[0]` → [`pause_ena`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L185) |  |
|  |  |  |  |  | [2] | `ctrl_reg[0]` → [`prog_thresh_ena`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L186) |  |
| `0x01200004` | `0x04` | `sw_almost_full_thresh` | RW | `0x00000000` | [31:0] | `ctrl_reg[1]` → [`sw_almost_full_thresh`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L189) |  |
| `0x01200008` | `0x08` | `sw_almost_empty_thresh` | RW | `0x00000000` | [31:0] | `ctrl_reg[2]` → [`sw_almost_empty_thresh`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L190) |  |
| `0x0120000C` | `0x0C` | `host_pause_mapping` | RW | `0x00000000` | [31:0] | `ctrl_reg[3]` → [`host_pause_mapping`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L191) | 哪些 host 埠送 PAUSE |
| `0x01200010` | `0x10` | `pause_quanta` | RW | `0x00000000` | [15:0] | `ctrl_reg[4]` → [`o_pause_quanta`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L192) | [15:0] |
|  |  |  |  |  | [15:0] | `ctrl_reg[4]` → [`quanta_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L342) |  |
|  |  |  |  |  | [15:0] | `ctrl_reg[4]` ← [`quanta_reg) begin`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L346) |  |
| `0x01200080` | `0x80` | `high_watermark` | RO |  | [31:0] | `stat_reg[0]` ← [`high_watermark`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L194) |  |
| `0x01200084` | `0x84` | `low_watermark` | RO |  | [31:0] | `stat_reg[1]` ← [`low_watermark`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L195) |  |
| `0x01200088` | `0x88` | `status` | RO |  | [31:0] | `stat_reg[2]` ← [`{saw_overflow, saw_underflow}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L196) | [1] overflow、[0] underflow |

`N_CTRL` = 5（RTL 用到 5 個）、`N_STAT` = 3（RTL 用到 3 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。


## rx_parser

頁面：[`rx_parser/rx_parser-regs.md`](../rx_parser/rx_parser-regs.md)，原始碼 [`fpga/nv_hsb_ip/rx_parser/rx_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)。

### `u_reg_map`（s_apb_reg）

[原始碼 L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L172)。參數：`N_CTRL = inst_dec_nctrl`（= 10）、`N_STAT = inst_dec_nstat`（= 2）、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x02000000`（Instruction Decoder Registers）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x02000000` | `0x00` | `inst_dec_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000004` | `0x04` | `inst_dec_ctrl` | RW | `0x00000000` | [8] | `ctrl_reg[eth_pkt_ctrl]` → [`inst_dec_stat_rst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L193) |  |
| `0x02000008` | `0x08` | `lpbk_udp_port` | RW | `0x00000000` | [15:0] | `ctrl_reg[lpbk_udp_port]` → [`cfg_lpbk_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L186) |  |
| `0x0200000C` | `0x0C` | `roce_ecb_dest_qp` | RW | `0x00001000` | [23:0] | `ctrl_reg[roce_ecb_dest_qp]` → [`cfg_roce_ecb_dest_qp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L188) |  |
| `0x02000010` | `0x10` | `inst_dec_rsvd_1` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000014` | `0x14` | `inst_dec_rsvd_2` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000018` | `0x18` | `static_hif_qp` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x0200001C` | `0x1C` | `inst_dec_ack_ctrl` | RW | `0x00000000` | [31:0] | `ctrl_reg[inst_dec_ack_ctrl]` → [`cfg_ack_ctrl`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L189) |  |
| `0x02000020` | `0x20` | `ecb_udp_port` | RW | `0x00002000` | [15:0] | `ctrl_reg[ecb_udp_port]` → [`cfg_ecb_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L185) |  |
| `0x02000024` | `0x24` | `stx_udp_port` | RW | `0x000012B7` | [15:0] | `ctrl_reg[stx_udp_port]` → [`cfg_stx_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L187) |  |
| `0x02000080` | `0x80` | `inst_dec_stat` | RO |  | [31:0] | `stat_reg[inst_dec_stat-stat_ofst]` ← [`'{default:0}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L191) |  |
| `0x02000084` | `0x84` | `ipv4_chksum_err_cnt` | RO |  | [31:0] | `stat_reg[ipv4_chksum_err_cnt-stat_ofst]` ← [`parser_ipv4_chksum_err_cnt[31:0]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L192) |  |

`N_CTRL` = 10（RTL 用到 6 個）、`N_STAT` = 2（RTL 用到 2 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。


## eth_pkt

頁面：[`eth_pkt/eth_pkt-regs.md`](../eth_pkt/eth_pkt-regs.md)，原始碼 [`fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv)。

### `u_reg_map`（s_apb_reg）

[原始碼 L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L64)。參數：`N_CTRL = eth_pkt_nctrl`（= 3）、`N_STAT = eth_pkt_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x02000100`（Ethernet Packet）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x02000100` | `0x00` | `eth_pkt_scratch` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000104` | `0x04` | `eth_pkt_ctrl` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000108` | `0x08` | `eth_pkt_hp_cnt` | RW | `0x00000000` |  | （RTL 沒有用到） |  |
| `0x02000180` | `0x80` | `eth_pkt_stat` | RO |  | [31:0] | `stat_reg[eth_pkt_stat-stat_ofst]` ← [`'{default:0}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L57) |  |

`N_CTRL` = 3（RTL 用到 0 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。


## spi_ctrl_fsm

頁面：[`spi_ctrl_fsm/spi_ctrl_fsm-regs.md`](../spi_ctrl_fsm/spi_ctrl_fsm-regs.md)，原始碼 [`fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv)。

### `u_reg_map`（s_apb_reg）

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


## i2c_ctrl_fsm

頁面：[`i2c_ctrl_fsm/i2c_ctrl_fsm-regs.md`](../i2c_ctrl_fsm/i2c_ctrl_fsm-regs.md)，原始碼 [`fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv)。

### `u_reg_map`（s_apb_reg）

[原始碼 L65](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L65)。參數：`N_CTRL = 6`、`N_STAT = 1`、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SAME_CLK = 1`。

**位址對照表**：基底 `0x03000200`（I2C）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x03000200` | `0x00` | `ctrl` | RW | `0x00000000` | [0] | `ctrl_reg[0]` → [`fsm_start`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L92) | [0] start、[1] 10-bit 位址、[25:16] 裝置位址 |
|  |  |  |  |  | [1] | `ctrl_reg[0]` → [`is_10b_addr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L93) |  |
|  |  |  |  |  | [25:16] | `ctrl_reg[0]` → [`device_address`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L94) |  |
| `0x03000204` | `0x04` | `bus_en` | RW | `0x00000000` | [$clog2(NUM_INST):0] | `ctrl_reg[1]` → [`reg_bus_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L95) | 選擇匯流排 |
| `0x03000208` | `0x08` | `len` | RW | `0x00000000` | [15:0] | `ctrl_reg[2]` → [`num_wr_bytes`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L96) | [15:0] 寫入 / [31:16] 讀取 byte 數 |
|  |  |  |  |  | [31:16] | `ctrl_reg[2]` → [`num_rd_bytes`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L97) |  |
| `0x0300020C` | `0x0C` | `clk_cnt` | RW | `0x00000000` | [15:0] | `ctrl_reg[3]` → [`clk_cnt`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L98) | [15:0] SCL 分頻 |
| `0x03000210` | `0x10` | `stretch_timeout` | RW | `0x004C4B40` | [31:0] | `ctrl_reg[4]` → [`i2c_scl_timeout`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L99) | reset 5,000,000 |
| `0x03000214` | `0x14` | `num_trans` | RW | `0x00000000` | [7:0] | `ctrl_reg[5]` → [`num_trans`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L100) | [7:0] |
| `0x03000280` | `0x80` | `status` | RO |  | [0] | `stat_reg[0]` ← [`o_busy`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L102) | [0] busy、[2] arbitration lost、[3] NACK、[4] done |
|  |  |  |  |  | [1] | `stat_reg[0]` ← [`'0`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L103) |  |
|  |  |  |  |  | [2] | `stat_reg[0]` ← [`i2c_al_err`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L104) |  |
| `0x03000300` | `0x100` | `data` | RW |  |  | （RTL 沒有用到） | 資料緩衝 |

`N_CTRL` = 6（RTL 用到 6 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。


## uart_ctrl_fsm

頁面：[`uart_ctrl_fsm/uart_ctrl_fsm-regs.md`](../uart_ctrl_fsm/uart_ctrl_fsm-regs.md)，原始碼 [`fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv)。

### `u_reg_map`（s_apb_reg）

[原始碼 L70](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L70)。參數：`N_CTRL = 5`、`N_STAT = 2`、`W_OFST = 8`、`SAME_CLK = 1`。

**位址對照表**：基底 `0x03000400`（UART）。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x03000400` | `0x00` | `ctrl` | RW | `0x00000000` | [0] | `ctrl_reg[0]` → [`uart_enable`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L118) | 啟用、TX / RX、loopback、資料位元、parity、FIFO reset、stop bit |
|  |  |  |  |  | [1] | `ctrl_reg[0]` → [`tx_enable`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L119) |  |
|  |  |  |  |  | [2] | `ctrl_reg[0]` → [`rx_enable`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L120) |  |
| `0x03000404` | `0x04` | `baud / thresh` | RW | `0x00000000` | [15:0] | `ctrl_reg[1]` → [`baud_div`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L125) | [15:0] 鮑率除數、[23:16] / [31:24] TX FIFO 門檻 |
|  |  |  |  |  | [23:16] | `ctrl_reg[1]` → [`tx_afull_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L152) |  |
|  |  |  |  |  | [31:24] | `ctrl_reg[1]` → [`tx_aempty_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L153) |  |
| `0x03000408` | `0x08` | `int_en` | RW | `0x00000000` | [0] | `ctrl_reg[2]` → [`tx_empty_int_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L200) |  |
|  |  |  |  |  | [1] | `ctrl_reg[2]` → [`tx_afull_int_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L201) |  |
|  |  |  |  |  | [2] | `ctrl_reg[2]` → [`tx_aempty_int_en`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L202) |  |
| `0x0300040C` | `0x0C` | `int_clr` | RW | `0x00000000` | [0] | `ctrl_reg[3]` → [`clear_tx_fifo_empty_sticky`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L430) |  |
|  |  |  |  |  | [1] | `ctrl_reg[3]` → [`clear_tx_fifo_afull_sticky`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L431) |  |
|  |  |  |  |  | [2] | `ctrl_reg[3]` → [`clear_tx_fifo_aempty_sticky`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L432) |  |
| `0x03000410` | `0x10` | `glitch` | RW | `0x00000000` | [3:0] | `ctrl_reg[4]` → [`glitch_window_width`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L213) | [3:0] 視窗寬度、[7:4] / [11:8] start / data 多數決門檻、[16] 濾波啟用 |
|  |  |  |  |  | [7:4] | `ctrl_reg[4]` → [`glitch_start_bit_majority`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L214) |  |
|  |  |  |  |  | [11:8] | `ctrl_reg[4]` → [`glitch_data_bit_majority`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L215) |  |
| `0x03000480` | `0x80` | `status` | RO |  | [0] | `stat_reg[0]` ← [`uart_tx_busy`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L220) |  |
|  |  |  |  |  | [1] | `stat_reg[0]` ← [`uart_rx_busy`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L221) |  |
|  |  |  |  |  | [2] | `stat_reg[0]` ← [`tx_fifo_full`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L222) |  |
| `0x03000484` | `0x84` | `int_status` | RO |  | [0] | `stat_reg[1]` ← [`tx_empty_int_status`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L236) |  |
|  |  |  |  |  | [1] | `stat_reg[1]` ← [`tx_afull_int_status`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L237) |  |
|  |  |  |  |  | [2] | `stat_reg[1]` ← [`tx_aempty_int_status`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L238) |  |
| `0x03000540` | `0x140` | `tx_data` | W |  |  | （RTL 沒有用到） | 讀回：TX FIFO 滿時 0xFF |
| `0x03000544` | `0x144` | `rx_data` | RO |  |  | （RTL 沒有用到） | 讀取時彈出 RX FIFO |
| `0x03000548` | `0x148` | `last_rx` | RO |  |  | （RTL 沒有用到） | 最後收到的 byte（`ctrl[10]` 清除） |

`N_CTRL` = 5（RTL 用到 5 個）、`N_STAT` = 2（RTL 用到 2 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。


## bridge_pkt_proc

頁面：[`bridge_pkt_proc/bridge_pkt_proc-regs.md`](../bridge_pkt_proc/bridge_pkt_proc-regs.md)，原始碼 [`fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv)。

### `u_reg_map`（s_apb_reg）

[原始碼 L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L117)。參數：`N_CTRL = bridge_nctrl`（= 5）、`N_STAT = bridge_nstat`（= 1）、`W_OFST = w_ofst`（= 8）、`SYNC_CLK = SYNC_CLK`（= 0）。

**位址對照表**：基底 `0x06000000`（Bridge（BRIDGE_IF_INST））。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x06000000` | `0x00` | `broadcast_ports` | RW | `0x00000000` | [j] | `ctrl_reg[0]` → [`will_rec[i][NUM_SENSOR+j]`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L461) | [NUM_HOST-1:0] 廣播 / PTP 埠 |
| `0x06000004` | `0x04` | `host0_fwd_mask` | RW | `0x00000000` |  | （RTL 沒有用到） | index 2h+1：host h 可轉送的 host 埠 |
| `0x06000008` | `0x08` | `host0_sub_mask` | RW | `0x00000000` |  | （RTL 沒有用到） | index 2h+2：host h 訂閱的 SIF 埠 |
| `0x06000080` | `0x80` | `bridge_stat` | RO |  | [31:0] | `stat_reg[bridge_stat-stat_ofst]` ← [`'{default:0}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L110) |  |

`N_CTRL` = 5（RTL 用到 3 個）、`N_STAT` = 1（RTL 用到 1 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。
