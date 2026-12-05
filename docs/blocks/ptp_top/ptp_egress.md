# `ptp_egress`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_egress`**（`u_ptp_egress`）

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_egress.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv)（114 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![ptp_egress block view](ptp_egress.svg)](ptp_egress.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](ptp_egress-logic.md) | PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0）… |

## 運作

PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0），下游的 `tready` 回接給內部，`o_ptp_egress_busy` 取自封包產生器的 busy。實際組封包的邏輯在 `vec_to_axis` 子模組裡。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `NUM_HOST` | `2` |  |
| `W_NUM_HOST` | `NUM_HOST#gt;1 ? $clog2(NUM_HOST) : 1` |  |
| `KEEP_WIDTH` | `AXI_DWIDTH/8` |  |
| `PTP_EGRESS_WIDTH` | `64*8` |  |
| `W_USER` | `17` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_top`](README.md) | [`u_ptp_egress`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L495) | `AXI_DWIDTH = AXI_DWIDTH`、`NUM_HOST = NUM_HOST`、`W_USER = W_USER`、`KEEP_WIDTH = KEEP_WIDTH`、`PTP_EGRESS_WIDTH = PTP_EGRESS_WIDTH` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `req_to_axis` | [`vec_to_axis_dyn_len`](../lib/vec_to_axis_dyn_len.md) |  | [L56](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L56-L60) |
| `assert_output_axis` | [`axis_checker`](../lib/axis_checker.md) | `ifdef ASSERT_ON`；assertion，不畫 | [L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L87-L99) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `req_to_axis` | `其他（輸出）` | o_ptp_egress_busy | `o_ptp_egress_busy` |
| `其他（輸入）` | `req_to_axis` | i_ptp_egress_data 等 3 條 | `i_ptp_egress_data`、`i_ptp_egress_len`、`i_ptp_egress_vld` |
| `req_to_axis` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tuser` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_ptp_egress_data` | 輸入 | `[PTP_EGRESS_WIDTH-1:0]` |
| `i_ptp_egress_vld` | 輸入 | 1 |
| `i_ptp_egress_len` | 輸入 | `[PTP_WIDTH-1:0]` |
| `o_ptp_egress_busy` | 輸出 | 1 |
| `i_hif_clk` | 輸入 | 1 |
| `i_hif_rst` | 輸入 | 1 |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `i_axis_tready` | 輸入 | 1 |

## 被誰使用

- [`ptp_top`](README.md)：`u_ptp_egress`
