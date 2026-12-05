# `axis_checker`

位置：[`HOLOLINK_top`](../README.md) › **`axis_checker`**（`assert_sif_input_axis`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_checker.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_checker.sv)（127 行）。分類：測試・資料產生。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_checker block view](axis_checker.svg)](axis_checker.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](axis_checker-logic.md) | 逐封包計算 byte 數：每個成交的 beat（`tvalid && tready`）把 `tkeep` 裡 1 的個數加進 `byte_count`… |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `axis_tvalid` | 輸入 | 1 |
| `axis_tlast` | 輸入 | 1 |
| `axis_tdata` | 輸入 | `[AXI_TDATA-1:0]` |
| `axis_tkeep` | 輸入 | `[AXI_TKEEP-1:0]` |
| `axis_tuser` | 輸入 | `[AXI_TUSER-1:0]` |
| `axis_tready` | 輸入 | 1 |
| `byte_count` | 輸出 | `[DWWIDTH-1:0]` |
| `byte_count_nxt` | 輸出 | `[DWWIDTH-1:0]` |

## 被誰使用

- [`dp_pkt_top`](../dp_pkt_top/README.md)：`assert_dp_pkt_input_axis`、`assert_dp_pkt_output_axis`
- [`eth_pkt`](../eth_pkt/README.md)：`assert_input_axis`、`assert_output_axis`
- [`ptp_egress`](../ptp_top/ptp_egress.md)：`assert_output_axis`
- [`ptp_ingress`](../ptp_top/ptp_ingress.md)：`assert_input_axis`
- [`HOLOLINK_top`](../README.md)：`assert_sif_input_axis`、`assert_sif_output_axis`、`assert_hif_input_axis`、`assert_hif_output_axis`
