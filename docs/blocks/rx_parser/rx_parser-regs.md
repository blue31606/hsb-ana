# `rx_parser`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › **暫存器**

[![暫存器](rx_parser-regs.svg)](rx_parser-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_map`（s_apb_reg）

[原始碼 L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L172)。參數：`N_CTRL = inst_dec_nctrl`（= 10）、`N_STAT = inst_dec_nstat`（= 2）、`W_OFST = w_ofst`（= 8）、`RST_VAL = RST_VAL`（= 0）、`SYNC_CLK = SYNC_CLK`（= 0）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x04` | 控制（RW） | `ctrl_reg[eth_pkt_ctrl]` | [L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L193) `assign inst_dec_stat_rst = ctrl_reg[eth_pkt_ctrl][8];` |
| `0x08` | 控制（RW） | `ctrl_reg[lpbk_udp_port]` | [L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L186) `assign cfg_lpbk_udp_port = ctrl_reg[lpbk_udp_port][15:0];` |
| `0x0C` | 控制（RW） | `ctrl_reg[roce_ecb_dest_qp]` | [L188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L188) `assign cfg_roce_ecb_dest_qp = ctrl_reg[roce_ecb_dest_qp][23:0];` |
| `0x1C` | 控制（RW） | `ctrl_reg[inst_dec_ack_ctrl]` | [L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L189) `assign cfg_ack_ctrl = ctrl_reg[inst_dec_ack_ctrl][31:0];` |
| `0x20` | 控制（RW） | `ctrl_reg[ecb_udp_port]` | [L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L185) `assign cfg_ecb_udp_port = ctrl_reg[ecb_udp_port][15:0];` |
| `0x24` | 控制（RW） | `ctrl_reg[stx_udp_port]` | [L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L187) `assign cfg_stx_udp_port = ctrl_reg[stx_udp_port][15:0];` |
| `0x80` | 狀態（RO） | `stat_reg[inst_dec_stat-stat_ofst]` | [L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L191) `assign stat_reg[inst_dec_stat-stat_ofst] = '{default:0};` |
| `0x84` | 狀態（RO） | `stat_reg[ipv4_chksum_err_cnt-stat_ofst]` | [L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L192) `assign stat_reg[ipv4_chksum_err_cnt-stat_ofst] = parser_ipv4_chksum_err_cnt[31:0];` |

`N_CTRL` = 10（RTL 用到 6 個）、`N_STAT` = 2（RTL 用到 2 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0200_0000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) | `rx_parser` | 0x1_0000 / host（HOST_IF_INST 個） | 12 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0200_0000` | [`inst_dec_scratch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L160) | RW | `0x00000000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_0004` | [`inst_dec_ctrl`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L161) | RW | `0x00000000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_0008` | [`lpbk_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L162) | RW | `0x00000000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_000C` | [`roce_ecb_dest_qp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L163) | RW | `0x00001000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_0010` | [`inst_dec_rsvd_1`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L164) | RW | `0x00000000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_0014` | [`inst_dec_rsvd_2`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L165) | RW | `0x00000000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_0018` | [`static_hif_qp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L166) | RW | `0x00000000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_001C` | [`inst_dec_ack_ctrl`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L167) | RW | `0x00000000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_0020` | [`ecb_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L168) | RW | `0x00002000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_0024` | [`stx_udp_port`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L169) | RW | `0x000012B7` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_0080` | [`inst_dec_stat`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L171) | RO |  | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
| `0x0200_0084` | [`ipv4_chksum_err_cnt`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reg_map/regmap_pkg.sv#L172) | RO |  | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) |  |
