# `dp_ram`

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md) › **`dp_ram`**（`data_buffer`）

原始碼：[`fpga/nv_hsb_ip/misc/dp_ram.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv)（159 行）。分類：緩衝・記憶體。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![dp_ram block view](dp_ram.svg)](dp_ram.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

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
| `RAM_TYPE` | `"SIMPLE"` | "SIMPLE" or "TRUE" |
| `MEM_STYLE` | `"AUTO"` | "LUT" / "BLOCK" / "AUTO" |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `MEM_STYLE`

`MEM_STYLE == "LUT"` 時 A、B 兩埠使用 `lut_mem`，`"BLOCK"` 時使用 `blk_mem`。

只有宣告、assign 或 always 的分支：

- `MEM_STYLE == "LUT"`：[L50–L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L50-L59)、[L93–L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L93-L111)
- `MEM_STYLE == "BLOCK"`：[L61–L70](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L61-L70)、[L113–L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L113-L131)
- 以上條件都不成立（`else`）：[L72–L81](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L72-L81)、[L133–L151](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L133-L151)

設定值：

- `MEM_STYLE` 預設 `"AUTO"`
- `dp_pkt_ts` 的 `u_dp_ram` 傳入 `"BLOCK"`
- `i2c_ctrl_fsm` 的 `data_buffer` 傳入 `"BLOCK"`
- `spi_ctrl_fsm` 的 `data_buffer` 傳入 `"BLOCK"`

### `RAM_TYPE`

`RAM_TYPE == "TRUE"`（true dual-port）時 B 埠可讀可寫；其他值時 B 埠只讀（simple dual-port）。

只有宣告、assign 或 always 的分支：

- `RAM_TYPE == "TRUE"`：[L94–L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L94-L103)、[L114–L123](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L114-L123)、[L134–L143](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L134-L143)
- 以上條件都不成立（`else`）：[L104–L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L104-L110)、[L124–L130](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L124-L130)、[L144–L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L144-L150)

設定值：

- `RAM_TYPE` 預設 `"SIMPLE"`
- `dp_pkt_ts` 的 `u_dp_ram` 傳入 `"SIMPLE"`
- `i2c_ctrl_fsm` 的 `data_buffer` 傳入 `"SIMPLE"`
- `spi_ctrl_fsm` 的 `data_buffer` 傳入 `"SIMPLE"`

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md) | [`u_dp_ram`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L183) | `DATA_WIDTH = W_PTP`、`RAM_DEPTH = N_INPT*4`、`ADDR_WIDTH = W_INPT+2`、`RAM_TYPE = "SIMPLE"`、`MEM_STYLE = "BLOCK"` |
| [`i2c_ctrl_fsm`](../i2c_ctrl_fsm/README.md) | [`data_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L197) | `DATA_WIDTH = 32`、`RAM_DEPTH = RAM_DEPTH`、`RAM_TYPE = "SIMPLE"`、`MEM_STYLE = "BLOCK"` |
| [`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md) | [`data_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L190) | `DATA_WIDTH = 32`、`RAM_DEPTH = RAM_DEPTH`、`RAM_TYPE = "SIMPLE"`、`MEM_STYLE = "BLOCK"` |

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
