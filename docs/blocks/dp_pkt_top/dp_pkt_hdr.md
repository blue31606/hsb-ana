# `dp_pkt_hdr`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **`dp_pkt_hdr`**（`hdr_formation`）

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv)（253 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![dp_pkt_hdr block view](dp_pkt_hdr.svg)](dp_pkt_hdr.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](dp_pkt_hdr-logic.md) | 把封包 header 以 AXI-Stream 送出（header 在資料之前）。 |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_axis_reg` | [`axis_reg`](../lib/axis_reg.md) |  | [L236](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L236-L239) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | i_coe_header 等 6 條 | `i_coe_header`、`i_header_type`、`i_metadata`、`i_roce_header`、`i_trigger`、`i_wr_imm` |
| `i_*（輸入）` | `本層邏輯` | i_* | `i_tuser` |
| `u_axis_reg` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_axis_reg` | `其他（輸出）` | o_busy | `o_busy` |
| `本層邏輯` | `u_axis_reg` | r_axis_* | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_roce_header` | 輸入 | `[ROCE_HDR_WIDTH-1:0]` |
| `i_coe_header` | 輸入 | `[COE_HDR_WIDTH-1:0]` |
| `i_wr_imm` | 輸入 | `[WR_IMM_SIZE-1:0]` |
| `i_metadata` | 輸入 | `[METADATA_SIZE-1:0]` |
| `i_header_type` | 輸入 | `[2:0]` |
| `i_trigger` | 輸入 | 1 |
| `i_tuser` | 輸入 | `[W_USER-1:0]` |
| `o_busy` | 輸出 | 1 |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[W_DATA-1:0]` |
| `o_axis_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `i_axis_tready` | 輸入 | 1 |

## 被誰使用

- [`dp_pkt_top`](README.md)：`hdr_formation`
