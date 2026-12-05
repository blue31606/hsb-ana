# `roce_ack`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/roce/roce_ack.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv)（644 行）。上層：[`rx_parser`](README.md)（`u_roce_ack`）。行為說明見 [roce_ack](../../modules/roce_ack.md)。

[![roce_ack block view](roce_ack.svg)](roce_ack.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `err_fifo` | `sc_fifo` |  | [L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L411-L415) |  |
| `roce_ack_to_axis` | `vec_to_axis` |  | [L452](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L452-L456) |  |
| `u_host_qp_ram` | `s_apb_ram` |  | [L549](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L549-L553) | [s_apb_ram](../lib/s_apb_ram.md) |
| `u_roce_icrc` | `roce_icrc` |  | [L585](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L585-L588) | [roce_icrc](../lib/roce_icrc.md) |
| `u_axis_out_buffer` | `axis_buffer` |  | [L612](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L612-L620) | [axis_buffer](../lib/axis_buffer.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_roce_icrc` | `u_axis_out_buffer` | crc_* | `crc_tdata`、`crc_tkeep`、`crc_tlast`、`crc_tuser`、`crc_tvalid` |
| `u_host_qp_ram` | `roce_ack_to_axis` | resp_data_be | `resp_data_be` |
| `u_host_qp_ram` | `本層邏輯` | host_qp_rd_valid | `host_qp_rd_valid` |
| `APB（輸入）` | `u_host_qp_ram` | APB | `i_apb_m2s` |
| `其他（輸入）` | `u_host_qp_ram` | host_qp_addr、host_qp_rd_en | `host_qp_addr`、`host_qp_rd_en` |
| `其他（輸入）` | `其他（輸出）` | o_is_err | `o_is_err` |
| `其他（輸入）` | `roce_ack_to_axis` | resp_valid | `resp_valid` |
| `其他（輸入）` | `本層邏輯` | i_eth_hdr 等 7 條 | `i_eth_hdr`、`i_ip_hdr`、`i_is_stx`、`i_pkt_done`、`i_pkt_is_err`、`i_stx_ready`、`i_udp_hdr` |
| `其他（輸入）` | `err_fifo` | i_rd_en | `i_rd_en` |
| `i_vlan_*（輸入）` | `本層邏輯` | i_vlan_* | `i_vlan_tuser` |
| `err_fifo` | `其他（輸出）` | o_empty、o_is_err | `o_empty`、`o_is_err` |
| `u_axis_out_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `roce_ack_to_axis` | `本層邏輯` | resp_busy | `resp_busy` |
| `roce_ack_to_axis` | `u_roce_icrc` | resp_* | `resp_tdata`、`resp_tkeep`、`resp_tlast`、`resp_tuser`、`resp_tvalid` |
| `本層邏輯` | `err_fifo` | pkt_err、pkt_err_wr | `pkt_err`、`pkt_err_wr` |
| `本層邏輯` | `roce_ack_to_axis` | vlan_tuser_r_* | `vlan_tuser_r` |

</details>
