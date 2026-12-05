# `axis_arb`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › **`axis_arb`**（`u_inp_axis_arb`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv)（169 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_arb block view](axis_arb.svg)](axis_arb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [封包仲裁](axis_arb-arb.md) | 每一路可選一級輸入暫存，`pkt_active` 讓仲裁器只在封包之間換人，選中的那一路經輸出 skid 暫存送出，並帶出來源 index。 |
| [本層邏輯](axis_arb-logic.md) | `pkt_active` 記住「目前得到授權的輸入正在送一個封包」… |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_in_axis_reg` | [`axis_reg`](axis_reg.md) | for（i<N_INPT）；if（REG[i]） | [L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L62-L65) |
| `axis_arb` | [`rrarb`](rrarb.md) | if（ARB_TYPE == " "） | [L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L116-L119) |
| `axis_arb` | [`priority_arb`](priority_arb.md) | else | [L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L129-L132) |
| `u_in_axis_reg` | [`axis_reg`](axis_reg.md) |  | [L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L155-L157) |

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

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_axis_tvalid` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tlast` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tdata` | 輸入 | `[W_DATA-1:0]` |
| `i_axis_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `i_axis_tuser` | 輸入 | `[W_USER-1:0]` |
| `o_axis_tready` | 輸出 | `[N_INPT-1:0]` |
| `o_axis_idx` | 輸出 | `[W_INDX-1:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[W_DATA-1:0]` |
| `o_axis_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `i_axis_tready` | 輸入 | 1 |

## 被誰使用

- [`eth_pkt`](../eth_pkt/README.md)：`u_data_cmd_arb`
- [`rx_ls_parser`](../rx_ls_parser/README.md)：`u_inp_axis_arb`、`u_out_axis_arb`
