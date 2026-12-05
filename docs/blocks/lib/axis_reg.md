# `axis_reg`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`axis_reg`**（`u_ls_axis_reg`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv)（105 行）。分類：緩衝・記憶體。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_reg block view](axis_reg.svg)](axis_reg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [skid](axis_reg-skid.md) | 一級 AXIS 暫存。 |
| [本層邏輯](axis_reg-logic.md) | AXI-Stream 暫存級，`SKID` 參數決定是否帶 skid buffer。 |

## 埠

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

## 被誰使用

- [`dp_pkt_hdr`](../dp_pkt_top/dp_pkt_hdr.md)：`u_axis_reg`
- [`dp_pkt_top`](../dp_pkt_top/README.md)：`u_axis_reg`
- [`eth_pkt`](../eth_pkt/README.md)：`u_arb_axis_reg`、`u_ins_axis_reg`
- [`axis_arb`](axis_arb.md)：`u_in_axis_reg`、`u_in_axis_reg`
- [`axis_buffer`](axis_buffer.md)：`u_axis_reg`
- [`axis_hdr`](axis_hdr.md)：`u_axis_reg`
- [`axis_remove`](axis_remove.md)：`u_axis_reg`
- [`ptp_ingress`](../ptp_top/ptp_ingress.md)：`ptp_axis_reg`
- [`roce_icrc`](roce_icrc.md)：`u_axis_reg_crc`、`u_axis_reg_ftr`
- [`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md)：`u_axis_in_reg`、`u_axis_reg`
- [`rx_parser`](../rx_parser/README.md)：`u_ls_axis_reg`
- [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)：`u_axis_reg`
