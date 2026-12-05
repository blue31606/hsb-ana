# `packetizer_static`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer_static.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv)（255 行）。上層：[`packetizer_top`](README.md)（`packetizer_static_inst`）。

[![packetizer_static block view](packetizer_static.svg)](packetizer_static.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_vp` | `virtual_port` | for `gen_vp`（vp_idx < VP_COUNT） | [L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L225-L232) | [virtual_port](virtual_port.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | din 等 8 條 | `din`、`din_bypass`、`din_stall`、`din_valid`、`din_wait`、`duplicate`、`pattern_cycle`、`pattern_select` |
| `din_*（輸入）` | `本層邏輯` | din_* | `din_tlast` |
| `u_vp` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_vp` | `其他（輸出）` | vp_almost_full、vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `本層邏輯` | `u_vp` | din_tlast_pipe_*<br/>＋din_valid_pipe 等 3 條 | `din_tlast_pipe`、`din_valid_pipe`、`sort_dout`、`vp_ctrl` |
| `本層邏輯` | `其他（輸出）` | pattern_latency 等 4 條 | `pattern_latency`、`pattern_ld_arr`、`pattern_max_addr`、`pattern_supported` |

</details>
