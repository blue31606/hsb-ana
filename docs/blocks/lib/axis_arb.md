# `axis_arb`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv)（169 行）。上層：[`eth_pkt`](../eth_pkt/README.md)（`u_data_cmd_arb`）、[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_inp_axis_arb`、`u_out_axis_arb`）。行為說明見 [lib](../../modules/lib.md)。

[![axis_arb block view](axis_arb.svg)](axis_arb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節：封包級仲裁

每一路可選一級輸入暫存，`pkt_active` 讓仲裁器只在封包之間換人，選中的那一路經輸出 skid 暫存送出，並帶出來源 index。

[![封包級仲裁](axis_arb_pkt.svg)](axis_arb_pkt.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_in_axis_reg` | `axis_reg` | for（i<N_INPT）；if（REG[i]） | [L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L62-L65) | [axis_reg](axis_reg.md) |
| `axis_arb` | `rrarb` | if（ARB_TYPE == " "） | [L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L116-L119) | [rrarb](rrarb.md) |
| `axis_arb` | `priority_arb` | else | [L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L129-L132) | [priority_arb](priority_arb.md) |
| `u_in_axis_reg` | `axis_reg` |  | [L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L155-L157) | [axis_reg](axis_reg.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_in_axis_reg` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `axis_arb` | `u_in_axis_reg` | gnt_idx | `gnt_idx` |
| `i_axis_*（輸入）` | `u_in_axis_reg` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `i_axis_*（輸入）` | `u_in_axis_reg` | r_axis_* | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |
| `i_axis_*（輸入）` | `axis_arb` | r_axis_* | `r_axis_tvalid` |
| `i_axis_*（輸入）` | `axis_arb` | r_axis_* | `r_axis_tvalid` |
| `u_in_axis_reg` | `其他（輸出）` | o_axis_idx_* | `o_axis_idx` |
| `u_in_axis_reg` | `u_in_axis_reg` | r_axis_* | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |
| `u_in_axis_reg` | `axis_arb` | r_axis_* | `r_axis_tvalid` |
| `u_in_axis_reg` | `axis_arb` | r_axis_* | `r_axis_tvalid` |
| `本層邏輯` | `axis_arb` | pkt_active | `pkt_active` |
| `本層邏輯` | `axis_arb` | pkt_active | `pkt_active` |

</details>
