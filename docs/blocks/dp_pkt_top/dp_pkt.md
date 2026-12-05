# `dp_pkt`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv)（262 行）。上層：[`dp_pkt_top`](README.md)（`dp_data_inst`）。行為說明見 [dp_pkt_top](../../modules/dp_pkt_top.md)。

[![dp_pkt block view](dp_pkt.svg)](dp_pkt.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `frame_crc_inst` | `lfsr_hc` |  | [L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L218-L220) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `frame_crc_inst` | `本層邏輯` | crc_out | `crc_out` |
| `i_axis_*（輸入）` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata` |
| `i_axis_*（輸入）` | `本層邏輯` | i_axis_* | `i_axis_tlast` |
| `其他（輸入）` | `本層邏輯` | i_tlast_done_*<br/>＋i_crc 等 4 條 | `i_crc`、`i_gnt_idx`、`i_pkt_len`、`i_pkt_len_en`、`i_tlast_done` |
| `本層邏輯` | `frame_crc_inst` | crc_axis_*<br/>＋crc_in | `crc_axis_tdata`、`crc_in` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `本層邏輯` | `其他（輸出）` | o_crc 等 6 條 | `o_crc`、`o_crc_idx`、`o_crc_valid`、`o_hif_not_busy_soon`、`o_unsync`、`o_unsync_cnt` |
| `本層邏輯` | `o_*（輸出）` | o_* | `o_tlast` |

</details>
