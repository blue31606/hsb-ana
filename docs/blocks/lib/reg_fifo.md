# `reg_fifo`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › **`reg_fifo`**（`crc_buffer`）

原始碼：[`fpga/nv_hsb_ip/misc/reg_fifo.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_fifo.sv)（99 行）。分類：控制・暫存器（APB）。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![reg_fifo block view](reg_fifo.svg)](reg_fifo.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `wr` | 輸入 | 1 |
| `din` | 輸入 | `[DATA_WIDTH-1:0]` |
| `full` | 輸出 | 1 |
| `rd` | 輸入 | 1 |
| `dval` | 輸出 | 1 |
| `dout` | 輸出 | `[DATA_WIDTH-1:0]` |
| `over` | 輸出 | 1 |
| `under` | 輸出 | 1 |
| `empty` | 輸出 | 1 |

## 被誰使用

- [`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)：`u_reg_fifo`
- [`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md)：`u_reg_fifo`
- [`roce_icrc`](roce_icrc.md)：`crc_buffer`
