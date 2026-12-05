# `vec_to_axis`

位置：[`HOLOLINK_top`](../README.md) › [`pause_gen`](../pause_gen/README.md) › **`vec_to_axis`**（`pause_to_axis`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv)（152 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![vec_to_axis block view](vec_to_axis.svg)](vec_to_axis.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](vec_to_axis-logic.md) | 本模組自己的 assign / always（逐行列出） |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `trigger` | 輸入 | 1 |
| `data` | 輸入 | `[DATA_WIDTH-1:0]` |
| `tuser` | 輸入 | `[W_USER-1:0]` |
| `is_busy` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[(AXI_DWIDTH/8)-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

## 被誰使用

- [`bootp`](../rx_ls_parser/bootp.md)：`bootp_to_axis`、`bootp_vend_to_axis`
- [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)：`int_to_axis`
- [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)：`ecb_to_axis_rdresp`、`ecb_to_axis_roce_hdr`
- [`roce_ack`](../rx_parser/roce_ack.md)：`roce_ack_to_axis`
- [`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md)：`hdr_to_axis`
- [`pause_gen`](../pause_gen/README.md)：`pause_to_axis`
