# `axis_hdr`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › **`axis_hdr`**（`u_axis_hdr`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_hdr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv)（264 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_hdr block view](axis_hdr.svg)](axis_hdr.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](axis_hdr-logic.md) | 本模組自己的 assign / always（逐行列出） |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_axis_reg` | [`axis_reg`](axis_reg.md) |  | [L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L249-L251) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i_axis_rx_*（輸入）` | `u_axis_reg` | hdr_axis_* | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid` |
| `其他（輸入）` | `本層邏輯` | i_hdr | `i_hdr` |
| `其他（輸入）` | `u_axis_reg` | hdr_axis_tdata 等 5 條 | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid` |
| `u_axis_reg` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_hdr` | 輸入 | `[HDR_WIDTH-1:0]` |
| `i_hdr_en` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_rx_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

## 被誰使用

- [`rx_ls_parser`](../rx_ls_parser/README.md)：`u_axis_hdr`
