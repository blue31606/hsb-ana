# `bootp`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/bootp/bootp.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv)（482 行）。上層：[`rx_ls_parser`](README.md)（`u_bootp`）。行為說明見 [rx_ls_parser](../../modules/rx_ls_parser.md)。

[![bootp block view](bootp.svg)](bootp.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_ctrl_cdc_apb` | `reg_cdc` |  | [L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L147-L150) |  |
| `bootp_to_axis` | `vec_to_axis` |  | [L317](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L317-L321) |  |
| `u_hsb_stat_sync` | `data_sync` |  | [L363](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L363-L366) |  |
| `bootp_vend_to_axis` | `vec_to_axis` |  | [L377](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L377-L381) |  |
| `axis_to_ciaddr` | `axis_to_vec` |  | [L424](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L424-L427) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `bootp_to_axis` | `本層邏輯` | axis_*、axis_is_busy_* | `axis_is_busy`、`axis_tuser` |
| `bootp_to_axis` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tvalid` |
| `bootp_to_axis` | `bootp_vend_to_axis` | axis_* | `axis_tlast` |
| `bootp_vend_to_axis` | `本層邏輯` | axis_vend_*、axis_vend_is_busy_* | `axis_vend_is_busy`、`axis_vend_tuser` |
| `bootp_vend_to_axis` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `axis_to_ciaddr` | `本層邏輯` | bootp_hdr、bootp_hdr_valid | `bootp_hdr`、`bootp_hdr_valid` |
| `u_hsb_stat_sync` | `bootp_vend_to_axis` | bootp_vend_data | `bootp_vend_data` |
| `i_axis_*（輸入）` | `axis_to_ciaddr` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tvalid` |
| `i_axis_*（輸入）` | `本層邏輯` | i_axis_* | `i_axis_tuser` |
| `其他（輸入）` | `bootp_vend_to_axis` | bootp_vend_data | `bootp_vend_data` |
| `其他（輸入）` | `本層邏輯` | i_dev_mac_addr 等 5 條 | `i_dev_mac_addr`、`i_eeprom_ip_addr`、`i_eeprom_ip_addr_vld`、`i_init`、`i_pkt_inc` |
| `其他（輸入）` | `u_hsb_stat_sync` | i_hsb_stat | `i_hsb_stat` |
| `其他（輸入）` | `u_ctrl_cdc_apb` | i_pps、i_ptp | `i_pps`、`i_ptp` |
| `u_ctrl_cdc_apb` | `bootp_vend_to_axis` | bootp_vend_data | `bootp_vend_data` |
| `u_ctrl_cdc_apb` | `本層邏輯` | ptp_sync_vld | `ptp_sync_vld` |
| `本層邏輯` | `bootp_to_axis` | axis_data_*<br/>＋trigger | `axis_data`、`trigger` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tuser` |
| `本層邏輯` | `其他（輸出）` | o_dev_ip_addr 等 6 條 | `o_dev_ip_addr`、`o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port`、`o_pld_len` |

</details>
