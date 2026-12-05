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

## 運作

逐封包計算 byte 數：每個成交的 beat（`tvalid && tready`）把 `tkeep` 裡 1 的個數加進 `byte_count`，遇到 `tlast` 時清為 0 重新開始。`byte_count_nxt` 是加上本拍之後的值，供檢查邏輯在 `tlast` 那拍比對封包長度。只用在模擬 / 除錯檢查。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `STBL_CHECK` | `1` |  |
| `NLST_BT_B2B` | `1` |  |
| `MIN_PKTL_CHK` | `1` |  |
| `MAX_PKTL_CHK` | `0` |  |
| `AXI_TDATA` | `64` |  |
| `AXI_TUSER` | `1` |  |
| `PKT_MIN_LENGTH` | `64` |  |
| `PKT_MAX_LENGTH` | `4096` |  |
| `SIMULATION` | `0` |  |
| `BWIDTH` | `8` |  |
| `WWIDTH` | `2*BWIDTH` |  |
| `DWWIDTH` | `2*WWIDTH` |  |
| `QWIDTH` | `8*BWIDTH` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt_top`](../dp_pkt_top/README.md) | [`assert_dp_pkt_input_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1610) | `STBL_CHECK = 1`、`NLST_BT_B2B = 0`、`MIN_PKTL_CHK = 0`、`MAX_PKTL_CHK = 0`、`AXI_TDATA = W_DATA`、`AXI_TUSER = 1`、`PKT_MAX_LENGTH = MTU` |
| [`dp_pkt_top`](../dp_pkt_top/README.md) | [`assert_dp_pkt_output_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1671) | `STBL_CHECK = 1`、`NLST_BT_B2B = 1`、`MIN_PKTL_CHK = 1`、`MAX_PKTL_CHK = 1`、`AXI_TDATA = W_DATA`、`AXI_TUSER = 17`、`PKT_MAX_LENGTH = MTU` |
| [`eth_pkt`](../eth_pkt/README.md) | [`assert_input_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L334) | `STBL_CHECK = 1`、`NLST_BT_B2B = 1`、`MIN_PKTL_CHK = 0`、`MAX_PKTL_CHK = 0`、`AXI_TDATA = W_DATA`、`AXI_TUSER = 17`、`PKT_MAX_LENGTH = `HOST_MTU` |
| [`eth_pkt`](../eth_pkt/README.md) | [`assert_output_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L369) | `STBL_CHECK = 1`、`NLST_BT_B2B = 1`、`MIN_PKTL_CHK = 0`、`MAX_PKTL_CHK = 0`、`AXI_TDATA = W_DATA`、`AXI_TUSER = 1`、`PKT_MAX_LENGTH = `HOST_MTU` |
| [`ptp_egress`](../ptp_top/ptp_egress.md) | [`assert_output_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L99) | `STBL_CHECK = 1`、`NLST_BT_B2B = 1`、`MIN_PKTL_CHK = 1`、`MAX_PKTL_CHK = 1`、`AXI_TDATA = AXI_DWIDTH`、`AXI_TUSER = W_USER`、`PKT_MAX_LENGTH = 68` |
| [`ptp_ingress`](../ptp_top/ptp_ingress.md) | [`assert_input_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L213) | `STBL_CHECK = 1`、`NLST_BT_B2B = 1`、`MIN_PKTL_CHK = 0`、`MAX_PKTL_CHK = 0`、`AXI_TDATA = AXI_DWIDTH`、`AXI_TUSER = W_USER`、`PKT_MAX_LENGTH = `HOST_MTU` |
| [`HOLOLINK_top`](../README.md) | [`assert_sif_input_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1811) | `STBL_CHECK = 1`、`NLST_BT_B2B = 0`、`MIN_PKTL_CHK = 0`、`MAX_PKTL_CHK = 0`、`AXI_TDATA = SIF_RX_WIDTH[n0]`、`AXI_TUSER = `DATAUSER_WIDTH`、`PKT_MAX_LENGTH = `HOST_MTU` |
| [`HOLOLINK_top`](../README.md) | [`assert_sif_output_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1849) | `STBL_CHECK = 1`、`NLST_BT_B2B = 1`、`MIN_PKTL_CHK = 0`、`MAX_PKTL_CHK = 0`、`AXI_TDATA = SIF_TX_WIDTH[n2]`、`AXI_TUSER = `DATAUSER_WIDTH`、`PKT_MAX_LENGTH = `HOST_MTU` |
| [`HOLOLINK_top`](../README.md) | [`assert_hif_input_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1886) | `STBL_CHECK = 1`、`NLST_BT_B2B = 0`、`MIN_PKTL_CHK = 0`、`MAX_PKTL_CHK = 0`、`AXI_TDATA = `HOST_WIDTH`、`AXI_TUSER = `HOSTUSER_WIDTH`、`PKT_MAX_LENGTH = `HOST_MTU` |
| [`HOLOLINK_top`](../README.md) | [`assert_hif_output_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1916) | `STBL_CHECK = 1`、`NLST_BT_B2B = 1`、`MIN_PKTL_CHK = 0`、`MAX_PKTL_CHK = 1`、`AXI_TDATA = `HOST_WIDTH`、`AXI_TUSER = `HOSTUSER_WIDTH`、`PKT_MAX_LENGTH = `HOST_MTU` |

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
