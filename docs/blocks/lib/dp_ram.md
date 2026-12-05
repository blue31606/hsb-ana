# `dp_ram`

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md) › **`dp_ram`**（`data_buffer`）

原始碼：[`fpga/nv_hsb_ip/misc/dp_ram.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv)（159 行）。分類：緩衝・記憶體。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![dp_ram block view](dp_ram.svg)](dp_ram.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](dp_ram-logic.md) | 雙埠 RAM 的行為模型，依參數選三種記憶體樣式（`lut_mem` 分散式、`blk_mem` block RAM、`mem` 一般）與兩種結構… |

## 運作

雙埠 RAM 的行為模型，依參數選三種記憶體樣式（`lut_mem` 分散式、`blk_mem` block RAM、`mem` 一般）與兩種結構：TDP（真雙埠，A、B 各自時脈、各自可寫）或 SDP（簡單雙埠，A 寫、B 讀，同用 `clk_a`）。每個埠在 `en` 時讀出（read-first：同拍寫入時讀到舊值），寫入由 `we` 控制；讀出延遲一拍（`rd_data_*` 暫存）。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `32` | bit width of data |
| `RAM_DEPTH` | `256` | bit width of internal ram addressing |
| `ADDR_WIDTH` | `$clog2(RAM_DEPTH)` | bit width of address |
| `RAM_TYPE` | `#quot; #quot;` | #quot;SIMPLE#quot; or #quot;TRUE#quot; |
| `MEM_STYLE` | `#quot; #quot;` | #quot;LUT#quot; / #quot;BLOCK#quot; / #quot;AUTO#quot; |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md) | [`u_dp_ram`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L183) | `DATA_WIDTH = W_PTP`、`RAM_DEPTH = N_INPT*4`、`ADDR_WIDTH = W_INPT+2`、`RAM_TYPE = #quot; #quot;`、`MEM_STYLE = #quot; #quot;` |
| [`i2c_ctrl_fsm`](../i2c_ctrl_fsm/README.md) | [`data_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L197) | `DATA_WIDTH = 32`、`RAM_DEPTH = RAM_DEPTH`、`RAM_TYPE = #quot; #quot;`、`MEM_STYLE = #quot; #quot;` |
| [`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md) | [`data_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L190) | `DATA_WIDTH = 32`、`RAM_DEPTH = RAM_DEPTH`、`RAM_TYPE = #quot; #quot;`、`MEM_STYLE = #quot; #quot;` |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk_a` | 輸入 | 1 |
| `en_a` | 輸入 | 1 |
| `we_a` | 輸入 | 1 |
| `din_a` | 輸入 | `[DATA_WIDTH-1:0]` |
| `addr_a` | 輸入 | `[ADDR_WIDTH-1:0]` |
| `dout_a` | 輸出 | `[DATA_WIDTH-1:0]` |
| `clk_b` | 輸入 | 1 |
| `en_b` | 輸入 | 1 |
| `we_b` | 輸入 | 1 |
| `din_b` | 輸入 | `[DATA_WIDTH-1:0]` |
| `addr_b` | 輸入 | `[ADDR_WIDTH-1:0]` |
| `dout_b` | 輸出 | `[DATA_WIDTH-1:0]` |

## 被誰使用

- [`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md)：`u_dp_ram`
- [`i2c_ctrl_fsm`](../i2c_ctrl_fsm/README.md)：`data_buffer`
- [`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md)：`data_buffer`
