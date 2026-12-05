# `rrarb`

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › **`rrarb`**（`u_rrarb_host`）

原始碼：[`fpga/nv_hsb_ip/misc/rrarb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv)（252 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![rrarb block view](rrarb.svg)](rrarb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節：grant 規則

上一拍的持有者 req 還在就繼續給它；不在且 `idle` 時才挑新的：round-robin 從 `ptr` 起找第一個 req（8 個一組分層搜尋），`ptr` 移到這次 grant 的下一個。何時算 `idle` 由使用端決定。

[![grant 規則](arb_lock.svg)](arb_lock.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `idle` | 輸入 | 1 |
| `req` | 輸入 | `[WIDTH-1:0]` |
| `gnt` | 輸出 | `[WIDTH-1:0]` |
| `gnt_idx` | 輸出 | `[PTR_W-1:0]` |

## 被誰使用

- [`dp_pkt_top`](../dp_pkt_top/README.md)：`axis_sif_arb`
- [`apb_switch`](apb_switch.md)：`rrarb_inst`
- [`axis_arb`](axis_arb.md)：`axis_arb`
- [`bridge_pkt_proc`](../bridge_pkt_proc/README.md)：`u_rrarb_host`、`u_rrarb_sensor`
- [`routing_table`](../routing_table/README.md)：`u_rrarb_host`、`u_rrarb_sensor`
