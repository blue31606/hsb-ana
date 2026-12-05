# `ptp_parser`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_parser`**（`u_ptp_parser`）

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_parser.sv)（126 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![ptp_parser block view](ptp_parser.svg)](ptp_parser.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 埠

<details><summary>21 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_is_gPTP` | 輸入 | 1 |
| `i_ptp_rx_data` | 輸入 | `[7:0]` |
| `i_ptp_rx_vld` | 輸入 | 1 |
| `i_ptp_domain` | 輸入 | `[7:0]` |
| `i_ptp_rx_axis_tuser` | 輸入 | `[W_USER-1:0]` |
| `o_sync_msg_vld` | 輸出 | 1 |
| `o_follow_up_msg_vld` | 輸出 | 1 |
| `o_dly_resp_msg_vld` | 輸出 | 1 |
| `o_pdly_req_msg_vld` | 輸出 | 1 |
| `o_pdly_resp_msg_vld` | 輸出 | 1 |
| `o_pdly_resp_follow_up_msg_vld` | 輸出 | 1 |
| `o_flag` | 輸出 | `[15:0]` |
| `o_cf_ns` | 輸出 | `[47:0]` |
| `o_src_clkid` | 輸出 | `[63:0]` |
| `o_src_portid` | 輸出 | `[15:0]` |
| `o_seq_id` | 輸出 | `[15:0]` |
| `o_timestamp` | 輸出 | `[79:0]` |
| `o_req_src_portidentity` | 輸出 | `[63:0]` |
| `o_req_src_portid` | 輸出 | `[15:0]` |

</details>

## 被誰使用

- [`ptp_top`](README.md)：`u_ptp_parser`
