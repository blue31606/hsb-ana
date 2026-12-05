# `virtual_port`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/packetizer/virtual_port.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv)（258 行）。上層：[`packetizer`](packetizer.md)（`vp_inst`）、[`packetizer_static`](packetizer_static.md)（`u_vp`）、[`packetizer_top`](README.md)（`bypass_vp`）。

一個 Virtual Port：依 `{select, commit}` 把 `din[select × VP_SIZE +: VP_SIZE]` 寫進 `axis_buffer`（雙時脈 FIFO，SIF → HIF），輸出端在 FIFO 還是 almost empty、又沒有 frame 結尾時先不放行，讓 `dp_pkt` 取資料時不會斷流。

[![virtual_port block view](virtual_port.svg)](virtual_port.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節：選段、跨時脈與輸出閘控

從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO；輸出 `tvalid` 要等 FIFO 夠一包、下游正在取，或已有 frame 結尾時才放行，所以 `dp_pkt_top` 取一包時不會斷流。

[![選段、跨時脈與輸出閘控](virtual_port_flow.svg)](virtual_port_flow.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_in_is_last_sync` | `pulse_sync` |  | [L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L198) | [pulse_sync](../lib/pulse_sync.md) |
| `axis_buffer` | `axis_buffer` |  | [L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L210-L220) | [axis_buffer](../lib/axis_buffer.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_buffer` | `其他（輸出）` | almost_full、is_empty | `almost_full`、`is_empty` |
| `其他（輸入）` | `寫入選擇` | ctrl 等 3 條 | `ctrl`、`din`、`din_valid` |
| `din_*（輸入）` | `寫入選擇` | din_* | `din_tlast` |
| `axis_buffer` | `輸出閘控` | fifo_aempty、fifo_full | `fifo_aempty`、`fifo_full` |
| `u_in_is_last_sync` | `輸出閘控` | in_is_last_sync | `in_is_last_sync` |
| `axis_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tlast`、`o_axis_tvalid` |
| `寫入選擇` | `axis_buffer` | din_tlast_r_*、vp_wr_data_* 等 3 組 | `din_tlast_r`、`vp_wr_data`、`wr_en` |
| `寫入選擇` | `u_in_is_last_sync` | in_is_last | `in_is_last` |
| `輸出閘控` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tkeep`、`o_axis_tuser` |

</details>
