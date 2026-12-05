# `axis_drop`

位置：[`HOLOLINK_top`](../README.md) › [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md) › **`axis_drop`**（`stx_axis_drop`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_drop.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop.sv)（176 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_drop block view](axis_drop.svg)](axis_drop.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 說明

### `axis_drop`

去掉開頭 `DROP_WIDTH` bit。`VAL_BITS = DROP_WIDTH mod DWIDTH`；之後每個輸出 beat = `{本拍[VAL_BITS-1:0], 前一拍[DWIDTH-1:VAL_BITS]}`，最後可能多送一拍（`SEND_PAD`）。輸出是組合邏輯，`tready` 直接傳遞。

## 運作

去掉每個封包**開頭**的 `DROP_WIDTH` bit，後面的資料往前補齊（與 `axis_drop_tail` 去尾端相對）。

- 狀態機：封包第一拍起進 `STATE_DROP`，被丟的拍不輸出；丟完後進 `STATE_SEND`，每拍輸出「本拍低 `VAL_BITS` + 上一拍剩下的高位」；`DROP_WIDTH` 剛好是整拍時走 `STATE_SEND_EVEN` 直接搬。
- 最後一拍：原資料往前移之後若還有剩（`tkeep_final` 上半不為 0），多送一拍 `STATE_SEND_PAD`；`tkeep` 依移動的 byte 數重算。
- 只有封包長於 `DROP_WIDTH` 時才有輸出；只有一拍的封包整包丟掉。

| 使用處 | `DROP_WIDTH` | 用途 |
|---|---|---|
| `ptp_ingress` | 14 × 8 | 去掉 Ethernet header（14 byte），留下 PTP 訊息本體給 `axis_to_ptp` 解析 |
| `roce_icrc` | 6 × 8 | 去掉目的 MAC（6 byte），剩下的來源 MAC + EtherType 正好 8 byte，接著被 `axis_mask` 蓋成全 1——ICRC 規定的 8 byte 填充欄位 |

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DROP_WIDTH` | `32` |  |
| `DWIDTH` | `64` |  |
| `W_KEEP` | `DWIDTH/8` |  |
| `W_USER` | `1` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_ingress`](../ptp_top/ptp_ingress.md) | [`ptp_axis_drop`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L96) | `DROP_WIDTH = 14*8`、`DWIDTH = AXI_DWIDTH`、`W_USER = W_USER` |
| [`roce_icrc`](roce_icrc.md) | [`axis_drop_hdr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L87) | `DROP_WIDTH = 6*8`、`DWIDTH = W_DATA` |
| [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md) | [`stx_axis_drop`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L81) | `DROP_WIDTH = HDR_BYTES*8`、`DWIDTH = AXI_DWIDTH`、`W_USER = DEST_USER_WIDTH` |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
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

- [`ptp_ingress`](../ptp_top/ptp_ingress.md)：`ptp_axis_drop`
- [`roce_icrc`](roce_icrc.md)：`axis_drop_hdr`
- [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md)：`stx_axis_drop`
