# `axis_mask`

位置：[`HOLOLINK_top`](../README.md) › [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) › **`axis_mask`**（`axis_ptp_mask`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_mask.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv)（124 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_mask block view](axis_mask.svg)](axis_mask.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](axis_mask-logic.md) | 對封包開頭的前 `MASK_CYCLES` 拍套用遮罩… |

## 運作

對封包開頭的前 `MASK_CYCLES` 拍套用遮罩：`STATE_MASK` 時每拍把 `i_mask` 的第 `cnt` 段依參數 `OP` 做 OR / AND / XOR 到 `tdata`，`cnt` 每拍加一；數完後（封包還沒結束）進 `STATE_SEND` 原樣通過，看到 `tlast` 回 `STATE_MASK` 並把 `cnt` 清 0，等下一個封包。`i_mask_en` 為 0 時完全不改資料。常用來改寫 header 欄位（例如把某些位元強制成固定值）。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `MASK_WIDTH` | `32` |  |
| `DWIDTH` | `64` |  |
| `W_KEEP` | `DWIDTH/8` |  |
| `OP` | `#quot; #quot;` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`roce_icrc`](roce_icrc.md) | [`axis_mask_data`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L123) | `MASK_WIDTH = 64*6`、`DWIDTH = W_DATA`、`OP = #quot; #quot;` |
| [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) | [`axis_ptp_mask`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L651) | `MASK_WIDTH = 224`、`DWIDTH = AXI_DWIDTH`、`OP = #quot; #quot;` |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_mask` | 輸入 | `[MASK_WIDTH-1:0]` |
| `i_mask_en` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | 1 |
| `i_axis_rx_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | 1 |
| `o_axis_tx_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

## 被誰使用

- [`roce_icrc`](roce_icrc.md)：`axis_mask_data`
- [`bridge_pkt_proc`](../bridge_pkt_proc/README.md)：`axis_ptp_mask`
