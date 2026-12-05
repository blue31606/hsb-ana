# `pause_gen`

位置：[`HOLOLINK_top`](../README.md) › **`pause_gen`**（`u_pause_gen`）

原始碼：[`fpga/nv_hsb_ip/sensor_tx/pause_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv)（239 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![pause_gen block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](pause_gen-logic.md) | 本模組自己的 assign / always（逐行列出） |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `pause_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) |  | [L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L174-L178) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | heartbeat | `heartbeat` |
| `其他（輸入）` | `pause_to_axis` | pause_pkt_be | `pause_pkt_be` |
| `pause_to_axis` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `pause_to_axis` | `其他（輸出）` | o_busy | `o_busy` |
| `本層邏輯` | `pause_to_axis` | en_pause | `en_pause` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tuser` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `pclk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `heartbeat` | 輸入 | 1 |
| `i_start` | 輸入 | 1 |
| `i_pause_time` | 輸入 | `[15:0]` |
| `i_dev_mac_addr` | 輸入 | `[47:0]` |
| `o_busy` | 輸出 | 1 |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | `[AXI_UWIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[AXI_KWIDTH-1:0]` |
| `i_axis_tready` | 輸入 | 1 |

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_pause_gen`
