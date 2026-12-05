# `rx_ls_parser`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv)（644 行）。上層：[`HOLOLINK_top`](../README.md)（`u_rx_ls_parser`）。行為說明見 [rx_ls_parser](../../modules/rx_ls_parser.md)。

[![rx_ls_parser block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_inp_axis_arb` | `axis_arb` |  | [L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L145-L151) | [axis_arb](../lib/axis_arb.md) |
| `u_arp_ping_pkt_proc` | `arp_ping_pkt_proc` |  | [L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L178-L183) | [arp_ping_pkt_proc](arp_ping_pkt_proc.md) |
| `ecb_rdwr_ctrl_inst` | `ecb_rdwr_ctrl` |  | [L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L219-L224) | [ecb_rdwr_ctrl](ecb_rdwr_ctrl.md) |
| `u_bootp` | `bootp` |  | [L263](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L263-L269) | [bootp](bootp.md) |
| `u_evt_int` | `ctrl_bus_evt_int` |  | [L309](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L309-L314) | [ctrl_bus_evt_int](ctrl_bus_evt_int.md) |
| `u_out_axis_arb` | `axis_arb` |  | [L357](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L357-L363) | [axis_arb](../lib/axis_arb.md) |
| `u_axis_hdr` | `axis_hdr` |  | [L528](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L528-L532) | [axis_hdr](../lib/axis_hdr.md) |
| `u_roce_icrc` | `roce_icrc` |  | [L564](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L564-L567) | [roce_icrc](../lib/roce_icrc.md) |
| `u_axis_buffer` | `axis_buffer` |  | [L596](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L596-L602) | [axis_buffer](../lib/axis_buffer.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_roce_icrc` | `u_axis_buffer` | crc_axis_* | `crc_axis_tdata`、`crc_axis_tkeep`、`crc_axis_tlast`、`crc_axis_tuser`、`crc_axis_tvalid` |
| `ecb_rdwr_ctrl_inst` | `u_axis_hdr` | hdr_crc_*<br/>＋header_be | `hdr_crc`、`header_be` |
| `u_bootp` | `u_axis_hdr` | header_be | `header_be` |
| `u_evt_int` | `u_axis_hdr` | header_be | `header_be` |
| `u_axis_hdr` | `u_roce_icrc` | hdr_axis_*<br/>＋hdr_out_crc | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid`、`hdr_out_crc` |
| `ecb_rdwr_ctrl_inst` | `本層邏輯` | host_ip_addr、pld_len | `host_ip_addr`、`pld_len` |
| `u_bootp` | `本層邏輯` | host_ip_addr、pld_len | `host_ip_addr`、`pld_len` |
| `u_evt_int` | `本層邏輯` | host_ip_addr、pld_len | `host_ip_addr`、`pld_len` |
| `APB（輸入）` | `ecb_rdwr_ctrl_inst` | APB | `i_apb_m2s_ecb` |
| `APB（輸入）` | `u_evt_int` | APB | `i_apb_m2s_evt`、`i_apb_m2s_ram` |
| `i_axis_*（輸入）` | `u_inp_axis_arb` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `其他（輸入）` | `u_bootp` | i_backward_compat_rev 等 10 條 | `i_backward_compat_rev`、`i_dev_mac_addr`、`i_eeprom_ip_addr`、`i_eeprom_ip_addr_vld`、`i_enum_data`、`i_hsb_stat`、`i_init_done`、`i_pkt_inc` …（共 10） |
| `其他（輸入）` | `u_axis_hdr` | header_be | `header_be` |
| `其他（輸入）` | `u_arp_ping_pkt_proc` | i_dev_mac_addr | `i_dev_mac_addr` |
| `其他（輸入）` | `u_evt_int` | i_evt_vec、i_ptp_hif | `i_evt_vec`、`i_ptp_hif` |
| `u_inp_axis_arb` | `u_arp_ping_pkt_proc` | lsi_axis_*、lsi_axis_vlan_* | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid`、`lsi_axis_vlan` |
| `u_inp_axis_arb` | `ecb_rdwr_ctrl_inst` | lsi_axis_*、lsi_axis_vlan_* | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid`、`lsi_axis_vlan` |
| `u_inp_axis_arb` | `u_bootp` | lsi_axis_* | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid` |
| `u_arp_ping_pkt_proc` | `u_out_axis_arb` | lso_axis_* | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `ecb_rdwr_ctrl_inst` | `u_out_axis_arb` | lso_axis_* | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `u_bootp` | `u_out_axis_arb` | lso_axis_* | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `u_evt_int` | `u_out_axis_arb` | lso_axis_* | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `ecb_rdwr_ctrl_inst` | `APB（輸出）` | APB | `o_apb_m2s_ecb` |
| `u_evt_int` | `APB（輸出）` | APB | `o_apb_m2s_evt` |
| `u_axis_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser` |
| `u_bootp` | `其他（輸出）` | o_dev_ip_addr | `o_dev_ip_addr` |
| `u_out_axis_arb` | `u_axis_hdr` | hdr_crc_*、out_axis_* 等 3 組<br/>＋hdr_en | `hdr_crc`、`hdr_en`、`out_axis_tdata`、`out_axis_tkeep`、`out_axis_tlast`、`out_axis_tuser`、`w_out_axis_tvalid` |
| `u_axis_buffer` | `本層邏輯` | wout_axis_*、wout_axis_thost_idx_* | `wout_axis_thost_idx`、`wout_axis_tvalid` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tvalid` |

</details>

## 本目錄的其他頁面

- [`arp_ping_pkt_proc`](arp_ping_pkt_proc.md)
- [`ecb_rdwr_ctrl`](ecb_rdwr_ctrl.md)
- [`bootp`](bootp.md)
- [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md)
- [`ctrl_bus_evt_fsm`](ctrl_bus_evt_fsm.md)
