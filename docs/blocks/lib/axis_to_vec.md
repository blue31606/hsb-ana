# `axis_to_vec`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`axis_to_vec`**（`axis_to_hdr`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv)（196 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_to_vec block view](axis_to_vec.svg)](axis_to_vec.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](axis_to_vec-logic.md) | 本模組自己的 assign / always（逐行列出） |

## 說明

### `axis_to_vec`

把封包前 `DATA_WIDTH` bit 收成向量；第 `i` 個 beat 放在 `[i×AXI_DWIDTH +: AXI_DWIDTH]`（低位是封包開頭）。收滿或封包提早結束的下一拍 `o_valid` 脈衝。狀態：`IDLE → WAIT（收滿）→ DONE（等 tlast）`。封包結束後清除高位，所以短封包的未收部分讀到 0。

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | 1 |
| `i_axis_rx_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `i_done` | 輸入 | 1 |
| `o_data` | 輸出 | `[DATA_WIDTH-1:0]` |
| `o_valid` | 輸出 | 1 |
| `o_busy` | 輸出 | 1 |
| `o_byte_cnt` | 輸出 | `[CNT_WIDTH-1:0]` |

## 被誰使用

- [`bootp`](../rx_ls_parser/bootp.md)：`axis_to_ciaddr`
- [`ptp_ingress`](../ptp_top/ptp_ingress.md)：`axis_to_ptp`
- [`routing_table`](../routing_table/README.md)：`axis_to_destmac`
- [`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md)：`axis_to_ciaddr`
- [`rx_parser`](../rx_parser/README.md)：`axis_to_hdr`
