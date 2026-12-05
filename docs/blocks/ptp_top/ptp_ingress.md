# `ptp_ingress`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_ingress.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv)（228 行）。上層：[`ptp_top`](README.md)（`u_ptp_ingress`）。行為說明見 [lib](../../modules/lib.md)。

[![ptp_ingress block view](ptp_ingress.svg)](ptp_ingress.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `ptp_axis_drop` | `axis_drop` |  | [L92](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L92-L96) |  |
| `u_axis_buffer` | `axis_buffer` |  | [L113](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L113-L119) | [axis_buffer](../lib/axis_buffer.md) |
| `ptp_axis_reg` | `axis_reg` |  | [L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L142-L145) | [axis_reg](../lib/axis_reg.md) |
| `axis_to_ptp` | `axis_to_vec` |  | [L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L156-L159) |  |
| `assert_input_axis` | `axis_checker` | `ifdef ASSERT_ON`；assertion，不畫 | [L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L201-L213) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_to_ptp` | `本層邏輯` | axis_busy_*<br/>＋ptp_ingress_data | `axis_busy`、`ptp_ingress_data` |
| `u_axis_buffer` | `ptp_axis_reg` | cdc_axis_* | `cdc_axis_tdata`、`cdc_axis_tkeep`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `ptp_axis_drop` | `u_axis_buffer` | drp_axis_* | `drp_axis_tdata`、`drp_axis_tkeep`、`drp_axis_tlast`、`drp_axis_tuser`、`drp_axis_tvalid` |
| `i_axis_*（輸入）` | `ptp_axis_drop` | inp_axis_* | `inp_axis_tdata`、`inp_axis_tkeep`、`inp_axis_tlast`、`inp_axis_tuser`、`inp_axis_tvalid` |
| `ptp_axis_reg` | `axis_to_ptp` | ptp_axis_reg_* | `ptp_axis_reg_tdata`、`ptp_axis_reg_tkeep`、`ptp_axis_reg_tlast`、`ptp_axis_reg_tvalid` |
| `ptp_axis_reg` | `本層邏輯` | ptp_axis_reg_* | `ptp_axis_reg_tuser` |
| `axis_to_ptp` | `其他（輸出）` | o_ptp_ingress_vld | `o_ptp_ingress_vld` |
| `本層邏輯` | `o_inp_axis_*（輸出）` | o_inp_axis_* | `o_inp_axis_tuser` |
| `本層邏輯` | `其他（輸出）` | o_ptp_ingress_data | `o_ptp_ingress_data` |
| `本層邏輯` | `axis_to_ptp` | ptp_done | `ptp_done` |

</details>
