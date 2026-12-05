# `ecb_rdwr_ctrl`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv)（777 行）。上層：[`rx_ls_parser`](README.md)（`ecb_rdwr_ctrl_inst`）。行為說明見 [rx_ls_parser](../../modules/rx_ls_parser.md)。

[![ecb_rdwr_ctrl block view](ecb_rdwr_ctrl.svg)](ecb_rdwr_ctrl.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L75-L80) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_axis_buffer` | `axis_buffer` |  | [L506](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L506-L513) | [axis_buffer](../lib/axis_buffer.md) |
| `ecb_to_axis_rdresp` | `vec_to_axis` |  | [L579](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L579-L582) |  |
| `ecb_to_axis_roce_hdr` | `vec_to_axis` |  | [L605](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L605-L608) |  |
| `u_apb_stat_sync` | `data_sync` |  | [L651](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L651-L655) |  |
| `u_apb_ctrl_sync` | `data_sync` |  | [L662](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L662-L666) |  |
| `u_rddata_sync` | `data_sync` |  | [L673](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L673-L677) |  |
| `u_cmd_addr_sync` | `data_sync` |  | [L684](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L684-L688) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_apb_stat_sync` | `本層邏輯` | apb_cmd_done_sync、cmd_err_sync | `apb_cmd_done_sync`、`cmd_err_sync` |
| `u_apb_ctrl_sync` | `本層邏輯` | apb_send_cmd_sync | `apb_send_cmd_sync` |
| `u_cmd_addr_sync` | `APB（輸出）` | APB | `o_apb_m2s` |
| `u_rddata_sync` | `u_axis_buffer` | apb_axis_tdata | `apb_axis_tdata` |
| `u_reg_map` | `ecb_to_axis_roce_hdr` | roce_hdr_data | `roce_hdr_data` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_axis_buffer` | apb_axis_* | `apb_axis_tdata` |
| `i_axis_*（輸入）` | `本層邏輯` | i_axis_* | `i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `ecb_to_axis_rdresp` | `本層邏輯` | vec_axis_*<br/>＋resp_vec_is_busy | `resp_vec_is_busy`、`vec_axis_tlast`、`vec_axis_tvalid` |
| `ecb_to_axis_roce_hdr` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata` |
| `ecb_to_axis_roce_hdr` | `本層邏輯` | roce_axis_*<br/>＋roce_hdr_is_busy | `roce_axis_tlast`、`roce_axis_tvalid`、`roce_hdr_is_busy` |
| `u_axis_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata` |
| `u_axis_buffer` | `本層邏輯` | rsp_axis_* | `rsp_axis_tlast`、`rsp_axis_tvalid` |
| `ecb_to_axis_rdresp` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata` |
| `本層邏輯` | `u_axis_buffer` | apb_axis_* | `apb_axis_tlast`、`apb_axis_tvalid` |
| `本層邏輯` | `u_apb_stat_sync` | apb_cmd_done、cmd_err | `apb_cmd_done`、`cmd_err` |
| `本層邏輯` | `u_apb_ctrl_sync` | apb_send_cmd | `apb_send_cmd` |
| `本層邏輯` | `u_cmd_addr_sync` | cmd_addr | `cmd_addr` |
| `本層邏輯` | `u_rddata_sync` | cmd_rddata | `cmd_rddata` |
| `本層邏輯` | `ecb_to_axis_roce_hdr` | ecb_is_roce、resp_trigger | `ecb_is_roce`、`resp_trigger` |
| `本層邏輯` | `其他（輸出）` | o_axis_is_roce_*<br/>＋o_dev_udp_port 等 5 條 | `o_axis_is_roce`、`o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port`、`o_pld_len` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `本層邏輯` | `ecb_to_axis_rdresp` | resp_data、resp_trigger | `resp_data`、`resp_trigger` |
| `本層邏輯` | `u_reg_map` | stat_reg | `stat_reg` |

</details>
