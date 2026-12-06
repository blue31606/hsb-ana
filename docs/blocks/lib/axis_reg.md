# `axis_reg`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`axis_reg`**（`u_ls_axis_reg`）

## 功能綜觀

一級 AXIS 暫存（register slice），可選擇有無 skid buffer：有 skid 時 `tready` 也被暫存，切斷前後兩級的組合路徑。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv)（105 行）。分類：資料路徑・緩衝。

## 方塊圖

[![axis_reg block view](axis_reg.svg)](axis_reg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 內部運作

機制專頁：

- [skid](axis_reg-skid.md)：一級 AXIS 暫存。

AXI-Stream 暫存級，`SKID` 參數決定是否帶 skid buffer。`load`（下游 ready 或輸出暫存器是空的）時把輸入載入輸出暫存器 `r_axis_*`；下游不 ready 而上游又送來一拍時，若有 skid，就把這一拍存進 `sr_axis_*`、`skid` 設 1、對上游的 ready 拉低；之後一能載入就先送 skid 裡的那拍。如此 ready 在上下游間也被打斷一拍，時序路徑不會穿過整條管線，又不丟資料。細節圖見 [skid buffer](../lib/axis_reg-skid.md)。

## 參考

<details markdown="1"><summary>參數（2）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DWIDTH` | `64` |  |
| `SKID` | `1` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt_hdr`](../dp_pkt_top/dp_pkt_hdr.md) | [`u_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L239) | `DWIDTH = W_DATA + W_KEEP + W_USER + 1`、`SKID = 1'b1` |
| [`dp_pkt_top`](../dp_pkt_top/README.md) | [`u_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1528) | `DWIDTH = W_DATA + W_KEEP + 1 + 1 + W_USER` |
| [`eth_pkt`](../eth_pkt/README.md) | [`u_arb_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L220) | `DWIDTH = W_DATA + W_KEEP + 1 + W_USER + 3` |
| [`eth_pkt`](../eth_pkt/README.md) | [`u_ins_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L283) | `DWIDTH = W_DATA + W_KEEP + 1 + 3` |
| [`axis_arb`](axis_arb.md) | [`u_in_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L65) | `DWIDTH = W_DATA + W_KEEP + 1 + W_USER`、`SKID = SKID[i]` |
| [`axis_arb`](axis_arb.md) | [`u_in_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L157) | `DWIDTH = W_DATA + W_KEEP + 1 + W_USER + W_INDX` |
| [`axis_buffer`](axis_buffer.md) | [`u_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L473) | `DWIDTH = CENTER_WIDTH + CENTER_KEEP_CNT_WIDTH + CENTER_WUSER + 1`、`SKID = OUTPUT_SKID` |
| [`axis_hdr`](axis_hdr.md) | [`u_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L251) | `DWIDTH = DWIDTH + W_KEEP + W_USER + 1` |
| [`axis_remove`](axis_remove.md) | [`u_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L392) | `DWIDTH = AXI_DWIDTH+W_KEEP+1+W_USER`、`SKID = 1` |
| [`ptp_ingress`](../ptp_top/ptp_ingress.md) | [`ptp_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L145) | `DWIDTH = AXI_DWIDTH+KEEP_WIDTH+1+W_USER`、`SKID = 1` |
| [`roce_icrc`](roce_icrc.md) | [`u_axis_reg_crc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L144) | `DWIDTH = W_DATA + W_KEEP + 1 + 1` |
| [`roce_icrc`](roce_icrc.md) | [`u_axis_reg_ftr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L318) | `DWIDTH = W_DATA + W_KEEP + W_USER + 1 + 1`、`SKID = ((i==0) \|\| (i==3))` |
| [`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md) | [`u_axis_in_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L74) | `DWIDTH = AXI_DWIDTH + (AXI_DWIDTH/8) + W_USER + 1 + 3` |
| [`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md) | [`u_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L266) | `DWIDTH = AXI_DWIDTH + (AXI_DWIDTH/8) + W_USER + 1` |
| [`rx_parser`](../rx_parser/README.md) | [`u_ls_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L819) | `DWIDTH = AXI_LS_DWIDTH + (AXI_LS_DWIDTH/8) + NUM_LS_INST + 1 + USER_WIDTH` |
| [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md) | [`u_axis_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L313) | `DWIDTH = CENTER_WIDTH + CENTER_KEEP_CNT_WIDTH + W_USER + 1`、`SKID = 1` |

</details>

<details markdown="1"><summary>埠（8）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[DWIDTH-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[DWIDTH-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

</details>

被誰使用：[`dp_pkt_hdr`](../dp_pkt_top/dp_pkt_hdr.md)（`u_axis_reg`）；[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_axis_reg`）；[`eth_pkt`](../eth_pkt/README.md)（`u_arb_axis_reg`、`u_ins_axis_reg`）；[`axis_arb`](axis_arb.md)（`u_in_axis_reg`、`u_in_axis_reg`）；[`axis_buffer`](axis_buffer.md)（`u_axis_reg`）；[`axis_hdr`](axis_hdr.md)（`u_axis_reg`）；[`axis_remove`](axis_remove.md)（`u_axis_reg`）；[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`ptp_axis_reg`）；[`roce_icrc`](roce_icrc.md)（`u_axis_reg_crc`、`u_axis_reg_ftr`）；[`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md)（`u_axis_in_reg`、`u_axis_reg`）；[`rx_parser`](../rx_parser/README.md)（`u_ls_axis_reg`）；[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`u_axis_reg`）
