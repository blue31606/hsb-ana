# `arp_ping_pkt_proc`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv)（280 行）。上層：[`rx_ls_parser`](README.md)（`u_arp_ping_pkt_proc`）。行為說明見 [rx_ls_parser](../../modules/rx_ls_parser.md)。

[![arp_ping_pkt_proc block view](arp_ping_pkt_proc.svg)](arp_ping_pkt_proc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_axis_in_reg` | `axis_reg` |  | [L72](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L72-L74) | [axis_reg](../lib/axis_reg.md) |
| `axis_to_ciaddr` | `axis_to_vec` |  | [L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L111-L114) |  |
| `hdr_to_axis` | `vec_to_axis` |  | [L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L210-L214) |  |
| `u_axis_reg` | `axis_reg` |  | [L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L264-L266) | [axis_reg](../lib/axis_reg.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_to_ciaddr` | `hdr_to_axis` | hdr_out_array、hdr_valid | `hdr_out_array`、`hdr_valid` |
| `hdr_to_axis` | `u_axis_reg` | w_axis_* | `w_axis_tdata`、`w_axis_tkeep`、`w_axis_tlast`、`w_axis_tvalid` |
| `hdr_to_axis` | `axis_to_ciaddr` | hdr_done | `hdr_done` |
| `hdr_to_axis` | `本層邏輯` | hdr_axis_* | `hdr_axis_tuser` |
| `i_arp_axis_*（輸入）` | `u_axis_in_reg` | i_arp_axis_*、inp_* | `i_arp_axis_tvalid`、`inp_tvalid` |
| `i_axis_*（輸入）` | `u_axis_in_reg` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser` |
| `其他（輸入）` | `本層邏輯` | i_dev_mac_addr | `i_dev_mac_addr` |
| `i_lpb_axis_*（輸入）` | `u_axis_in_reg` | i_lpb_axis_*、inp_* | `i_lpb_axis_tvalid`、`inp_tvalid` |
| `i_ping_axis_*（輸入）` | `u_axis_in_reg` | i_ping_axis_*、inp_* | `i_ping_axis_tvalid`、`inp_tvalid` |
| `u_axis_in_reg` | `本層邏輯` | in_arp_axis_* | `in_arp_axis_tvalid` |
| `u_axis_in_reg` | `axis_to_ciaddr` | in_axis_*<br/>＋hdr_done | `hdr_done`、`in_axis_tdata`、`in_axis_tkeep`、`in_axis_tlast`、`in_axis_tvalid` |
| `u_axis_in_reg` | `u_axis_reg` | w_axis_* | `w_axis_tdata`、`w_axis_tkeep`、`w_axis_tlast`、`w_axis_tuser`、`w_axis_tvalid` |
| `u_axis_in_reg` | `hdr_to_axis` | hdr_out_array | `hdr_out_array` |
| `u_axis_reg` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_axis_reg` | `axis_to_ciaddr` | hdr_done | `hdr_done` |

</details>
