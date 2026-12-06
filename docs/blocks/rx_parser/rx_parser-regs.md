# `rx_parser`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › **暫存器**

## 概要

`rx_parser` 的 APB 暫存器：`u_reg_map`（s_apb_reg）。基底：`0x02000000`（Instruction Decoder Registers）。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](rx_parser-regs.svg)](rx_parser-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_reg_map`（s_apb_reg）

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

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0200_0000` | [Instruction Decoder Registers](../rx_parser/README.md#暫存器) | `rx_parser` | 0x1_0000 / host（HOST_IF_INST 個） | 12 |
