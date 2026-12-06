# `HOLOLINK_top`

原始碼：[`fpga/nv_hsb_ip/top/HOLOLINK_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv)（1934 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](viewer.html) 用瀏覽器開啟。

## 方塊圖

[![HOLOLINK_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [頂層 glue](HOLOLINK_top-logic.md) | 頂層自己的 always / assign… |

## 說明

HSB IP 的頂層。左邊是 host 埠（HIF）與感測器埠（SIF）的輸入，右邊是送往 MAC 的輸出；中間依功能分成 Data Plane（`packetizer_top` → `dp_pkt_top` → `eth_pkt`）、控制平面（`rx_parser` → `rx_ls_parser`、APB 暫存器）、PTP、感測器 TX、周邊控制器。每個方塊都可以點進去，一路往下到沒有子 instance 的模組。

Bridge 模式（`BRIDGE_IF_INST`）、測試資料產生器（`SIF_RX_DATA_GEN`）等由 `ifdef 選擇的 instance 都畫在圖上，以虛線框表示；實際合成哪些由板級的 `HOLOLINK_def.svh` 決定。

### 系統層級

| 頁面 | 內容 |
|---|---|
| [架構總覽](system/overview.md) | HSB 在 FPGA 裡的位置、時脈域與跨時脈地圖、編譯參數、資料路徑全貌、`eth_pkt` 輸入埠分配 |
| [位址空間與 RAM](system/memory-map.md) | 解碼層級與位址表 |
| [暫存器總表](system/registers.md) | 全部 APB 暫存器 |
| [暫存器與 RAM 對照總表](system/regmap.md) | 每個暫存器的位元欄位與 RTL 接線、APB RAM 的配置（含 4K / 非 4K） |
| [周邊控制器總覽](system/peripherals.md) | I2C / SPI / UART / GPIO 的共通部分 |
| [跨時脈元件](system/cdc.md) | CDC 元件與 HSB 中的使用位置 |
| [共用元件](lib/README.md) | `lib_axis/`、`lib_apb/`、`misc/` 的元件一覽 |
| [圖的讀法](system/reading.md) | 顏色、擺放、連線與頁面順序的規則 |

### 匯流排多工（`HOLOLINK_top`）

[L1036–L1131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1036-L1131)：

| | 選中的匯流排 | 未選中的匯流排 |
|---|---|---|
| SPI | 驅動 CS、SCK、SDIO | CS = 1、SCK = 0、SDIO 不驅動 |
| I2C | SCL / SDA 由控制器驅動 | `*_en = 1`（釋放，open-drain 拉高） |

一次只能使用一組匯流排。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `BUILD_REV` | `48'h0` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `REG_INST`

| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 頂層有 `o_apb_psel[N-1:0]` 等 APB 埠，內部 APB 匯流排接出給使用者的 N 個 register 區塊；`NUM_REG_INST = N`。 |
| 未定義 | 沒有這組埠，內部回應 `pready / prdata / pserr` 綁 0；`NUM_REG_INST = 0`。 |

只有宣告、assign 或 always 的分支：

- 定義了 `REG_INST`：[L34–L44](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L34-L44)、[L169–L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L169-L171)、[L604–L613](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L604-L613)
- `else`：未定義 REG_INST：[L171–L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L171-L173)、[L613–L617](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L613-L617)

設定值：

- `REG_INST`：定義於 cpnx100-eth-sensor-bridge（`8`）、mfp200-eth-sensor-bridge（`1`）、mipi_cpnx_ref_design（`8`）、rfsoc-pynq（`8`）、s10_sensor_bridge（`8`）

### `ENUM_EEPROM`

| 狀態 | RTL 行為 |
|---|---|
| 定義 | 產生 `eeprom_info`：開機後經 I2C 讀 EEPROM，提供 MAC 位址、board 版本 / 序號、base IP 與 CRC 檢查結果；APB master 2 由它使用。 |
| 未定義 | 頂層多出 `i_mac_addr`、`i_board_sn`、`i_enum_vld` 三個輸入；`dev_mac_addr` 直接由 `i_mac_addr` 打一拍，序號取 `i_board_sn`，base IP 為 0，`eeprom_ip_addr_vld = 0`。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `ENUM_EEPROM` | `u_eeprom_info`（eeprom_info） | [L820–L852](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L820-L852) |

只有宣告、assign 或 always 的分支：

- 未定義 `ENUM_EEPROM`：[L48–L52](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L48-L52)
- `else`：未定義 ENUM_EEPROM：[L852–L871](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L852-L871)

設定值：

- `ENUM_EEPROM`：定義於 cpnx100-eth-sensor-bridge、mfp200-eth-sensor-bridge、mipi_cpnx_ref_design、s10_sensor_bridge；未定義於 rfsoc-pynq

### `SENSOR_RX_IF_INST`

| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 頂層有 N 組 sensor RX 埠；產生 N 個 `packetizer_top`、`dp_pkt_top`，以及（定義 `SIF_RX_DATA_GEN` 時）N 個 `data_gen`；`reset_gen` 產生 N 個 `o_sif_rx_rst`。 |
| 未定義 | `NUM_SENSOR_RX = 1` 作為宣告寬度，`sif_rx_clk = 0`；不產生 packetizer / dp_pkt，`dp_axis_*` 全為 0，sensor RX 與 config RAM 的 APB 回應為 0。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `SENSOR_RX_IF_INST` | `u_sen_rx_data_gen`（data_gen） | [L1336–L1428](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1336-L1428) |
| 定義了 `SENSOR_RX_IF_INST` | `packetizer_top_inst`（packetizer_top）、`u_dp_pkt_top`（dp_pkt_top） | [L1436–L1599](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1436-L1599) |
| 定義了 `SENSOR_RX_IF_INST` | `assert_sif_input_axis`（axis_checker） | [L1793–L1825](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1793-L1825) |

只有宣告、assign 或 always 的分支：

- 定義了 `SENSOR_RX_IF_INST`：[L57–L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L57-L68)、[L184–L195](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L184-L195)
- `else`：未定義 SENSOR_RX_IF_INST：[L195–L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L195-L206)、[L1599–L1613](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1599-L1613)

設定值：

- `SENSOR_RX_IF_INST`：定義於 cpnx100-eth-sensor-bridge（`3`）、mfp200-eth-sensor-bridge（`2`）、mipi_cpnx_ref_design（`2`）、rfsoc-pynq（`4`）、s10_sensor_bridge（`1`）

### `SENSOR_TX_IF_INST`

| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 頂層有 N 組 sensor TX 埠；產生 `sensor_tx_pkt_proc`、N 個 `tx_stream_buffer` 與 `pause_gen`；`rx_parser` 的 `N_QP = N`，`stx_is_ready` 來自 `tx_stream_buffer`。 |
| 未定義 | `NUM_SENSOR_TX = 0`、`stx_is_ready = 1`；pause 輸出與 sensor TX 的 APB 回應綁 0。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `SENSOR_TX_IF_INST` | `u_sensor_tx_pkt_proc`（sensor_tx_pkt_proc）、`u_tx_stream_buffer`（tx_stream_buffer）、`u_pause_gen`（pause_gen） | [L1639–L1760](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1639-L1760) |
| 定義了 `SENSOR_TX_IF_INST` | `assert_sif_output_axis`（axis_checker） | [L1827–L1863](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1827-L1863) |

只有宣告、assign 或 always 的分支：

- 定義了 `SENSOR_TX_IF_INST`：[L70–L81](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L70-L81)、[L208–L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L208-L219)、[L370–L372](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L370-L372)、[L390–L392](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L390-L392)
- `else`：未定義 SENSOR_TX_IF_INST：[L219–L229](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L219-L229)、[L372–L375](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L372-L375)、[L1760–L1768](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1760-L1768)

設定值：

- `SENSOR_TX_IF_INST`：定義於 cpnx100-eth-sensor-bridge（`1`）、rfsoc-pynq（`4`）、s10_sensor_bridge（`1`）；未定義於 mfp200-eth-sensor-bridge、mipi_cpnx_ref_design

### `SPI_INST`

定義時產生 `spi_ctrl_fsm`（`PERI_RAM_DEPTH` 有定義時傳入 `RAM_DEPTH`）並接出 SPI 埠；未定義時該 APB 位置的 `pready / prdata / pserr` 綁 0。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `SPI_INST` | `spi_ctrl_inst`（spi_ctrl_fsm） | [L1036–L1074](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1036-L1074) |

只有宣告、assign 或 always 的分支：

- 定義了 `SPI_INST`：[L107–L114](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L107-L114)
- `else`：未定義 SPI_INST：[L1074–L1080](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1074-L1080)

設定值：

- `SPI_INST`：定義於 cpnx100-eth-sensor-bridge（`2`）、mfp200-eth-sensor-bridge（`1`）、mipi_cpnx_ref_design（`1`）、rfsoc-pynq（`1`）、s10_sensor_bridge（`2`）

### `I2C_INST`

定義時產生 `i2c_ctrl_fsm`（`PERI_RAM_DEPTH` 有定義時傳入 `RAM_DEPTH`）並接出 I2C 埠；未定義時該 APB 位置的回應綁 0。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `I2C_INST` | `i2c_ctrl_inst`（i2c_ctrl_fsm） | [L1086–L1125](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1086-L1125) |

只有宣告、assign 或 always 的分支：

- 定義了 `I2C_INST`：[L115–L121](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L115-L121)
- `else`：未定義 I2C_INST：[L1125–L1131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1125-L1131)

設定值：

- `I2C_INST`：定義於 cpnx100-eth-sensor-bridge（`4`）、mfp200-eth-sensor-bridge（`3`）、mipi_cpnx_ref_design（`4`）、rfsoc-pynq（`1`）、s10_sensor_bridge（`2`）

### `UART_INST`

定義時產生 `uart_ctrl_fsm` 並接出 UART 埠；未定義時該 APB 位置的回應綁 0。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `UART_INST` | `uart_ctrl_inst`（uart_ctrl_fsm） | [L1136–L1158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1136-L1158) |

只有宣告、assign 或 always 的分支：

- 定義了 `UART_INST`：[L122–L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L122-L129)
- `else`：未定義 UART_INST：[L1158–L1161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1158-L1161)

設定值：

- `UART_INST`：定義於 cpnx100-eth-sensor-bridge（`1`）；未定義於 mfp200-eth-sensor-bridge、mipi_cpnx_ref_design、rfsoc-pynq、s10_sensor_bridge

### `EXT_PTP`

| 狀態 | RTL 行為 |
|---|---|
| 未定義 | 產生 `ptp_top`：內部 PTP 時鐘，頂層輸出 `o_ptp_sec`、`o_ptp_nanosec`、`o_pps`；PTP 封包經 `ptp_tx_axis_*` 送出。 |
| 定義 | 不產生 `ptp_top`；頂層改為輸入 `i_ptp_sec`、`i_ptp_nanosec`，直接作為內部時間；`ptp_frac_nano_sec = 0`；`pps` 由 `i_ptp_sec[0]` 變化產生一拍脈衝；PTP TX 與其 APB 回應綁 0。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 未定義 `EXT_PTP` | `u_ptp_top`（ptp_top） | [L689–L742](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L689-L742) |

只有宣告、assign 或 always 的分支：

- 未定義 `EXT_PTP`：[L144–L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L144-L148)
- `else`：定義了 EXT_PTP：[L148–L151](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L148-L151)、[L742–L767](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L742-L767)

設定值：

- `EXT_PTP`：各板級都未定義

### `SYNC_CLK_HIF_APB`

定義時 `localparam SYNC_CLK_HIF_APB = 1`，否則 0；傳給 `dp_pkt_top` 的 `SYNC_CLK`，表示 host 時脈與 APB 時脈同源。

只有宣告、assign 或 always 的分支：

- 定義了 `SYNC_CLK_HIF_APB`：[L157–L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L157-L159)
- `else`：未定義 SYNC_CLK_HIF_APB：[L159–L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L159-L161)

設定值：

- `SYNC_CLK_HIF_APB`：各板級都未定義

### `SYNC_CLK_HIF_PTP`

定義時 `localparam SYNC_CLK_HIF_PTP = 1`，否則 0，表示 host 時脈與 PTP 時脈同源。

只有宣告、assign 或 always 的分支：

- 定義了 `SYNC_CLK_HIF_PTP`：[L163–L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L163-L165)
- `else`：未定義 SYNC_CLK_HIF_PTP：[L165–L167](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L165-L167)

設定值：

- `SYNC_CLK_HIF_PTP`：各板級都未定義

### `DISABLE_VLAN`

定義時 `localparam VLAN_DISABLE = 1`，否則 0；傳給每個 `rx_parser` 與 `eth_pkt` 的 `VLAN_DISABLE`（各值的行為見這兩個模組頁）。

只有宣告、assign 或 always 的分支：

- 定義了 `DISABLE_VLAN`：[L175–L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L175-L177)
- `else`：未定義 DISABLE_VLAN：[L177–L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L177-L179)

設定值：

- `DISABLE_VLAN`：各板級都未定義

### `SIF_TX_ROCE_RC_ENABLE`

定義時傳給 `rx_parser` `ENABLE_ROCE_ACK = 1`（產生 `roce_ack`），否則不傳入、使用預設 0。

只有宣告、assign 或 always 的分支：

- 定義了 `SIF_TX_ROCE_RC_ENABLE`：[L393–L395](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L393-L395)

設定值：

- `SIF_TX_ROCE_RC_ENABLE`：各板級都未定義

### `N_INIT_REG`

| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 產生 `sys_init`：開機後依 `init_reg` 表經 APB master 1 寫入 N 筆暫存器，完成後 `sys_init_done = 1`。 |
| 未定義 | APB master 1 綁 0；`sys_init_done` 在 APB reset 解除後下一拍就變 1。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `N_INIT_REG` | `u_sys_init`（sys_init） | [L538–L552](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L538-L552) |

只有宣告、assign 或 always 的分支：

- `else`：未定義 N_INIT_REG：[L552–L562](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L552-L562)

設定值：

- `N_INIT_REG`：定義於 cpnx100-eth-sensor-bridge（`22`）、mfp200-eth-sensor-bridge（`1`）、mipi_cpnx_ref_design（`16`）、rfsoc-pynq（`1`）、s10_sensor_bridge（`2`）

### `BRIDGE_IF_INST`

| 狀態 | RTL 行為 |
|---|---|
| 定義 | Bridge 模式：產生 `axis_buffer`（sensor RX 緩衝）、`routing_table`、`bridge_pkt_proc`，sensor 介面與 host 之間做封包轉送；不產生 `data_gen`、`packetizer_top`、`dp_pkt_top`、sensor TX 路徑；`ptp_tx_axis_tvalid_gated = 0`。 |
| 未定義 | 一般模式：sensor RX 走 packetizer → dp_pkt，sensor TX 走 `sensor_tx_pkt_proc` → `tx_stream_buffer`；bridge 輸出 `btx_axis_*` 綁 0、`brx_axis_tready = 1`；PTP TX 只接到 host 0。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `BRIDGE_IF_INST` | `u_axis_sif_rx_buffer`（axis_buffer）、`u_routing_table`（routing_table）、`u_bridge_pkt_proc`（bridge_pkt_proc） | [L1168–L1320](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1168-L1320) |
| 未定義 `BRIDGE_IF_INST` | `u_sen_rx_data_gen`（data_gen） | [L1335–L1429](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1335-L1429) |
| 未定義 `BRIDGE_IF_INST` | `packetizer_top_inst`（packetizer_top）、`u_dp_pkt_top`（dp_pkt_top） | [L1435–L1615](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1435-L1615) |
| 未定義 `BRIDGE_IF_INST` | `u_sensor_tx_pkt_proc`（sensor_tx_pkt_proc）、`u_tx_stream_buffer`（tx_stream_buffer）、`u_pause_gen`（pause_gen） | [L1638–L1769](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1638-L1769) |

只有宣告、assign 或 always 的分支：

- 定義了 `BRIDGE_IF_INST`：[L680–L682](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L680-L682)
- `else`：未定義 BRIDGE_IF_INST：[L682–L687](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L682-L687)、[L1320–L1330](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1320-L1330)
- `else`：定義了 BRIDGE_IF_INST：[L1615–L1633](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1615-L1633)、[L1769–L1785](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1769-L1785)

設定值：

- `BRIDGE_IF_INST`：各板級都未定義

### `PERI_RAM_DEPTH`

定義時把值傳給 `spi_ctrl_fsm` / `i2c_ctrl_fsm` 的 `RAM_DEPTH`；未定義時兩者使用各自的預設深度。

只有宣告、assign 或 always 的分支：

- 定義了 `PERI_RAM_DEPTH`：[L1056–L1058](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1056-L1058)、[L1106–L1108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1106-L1108)

設定值：

- `PERI_RAM_DEPTH`：各板級都未定義

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `SIMULATION`：[L1139–L1141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1139-L1141)、[L1806–L1808](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1806-L1808)、[L1844–L1846](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1844-L1846)、[L1881–L1883](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1881-L1883)、[L1911–L1913](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1911-L1913)
- `else`：未定義 SIMULATION：[L1141–L1143](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1141-L1143)
- 未定義 `SIMULATION`：[L1545–L1551](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1545-L1551)
- `else`：定義了 SIMULATION：[L1551–L1553](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1551-L1553)

設定值：

- `SIMULATION`：各板級都未定義

### `SIF_RX_DATA_GEN`

| 狀態 | RTL 行為 |
|---|---|
| 定義 | 每個 sensor RX 產生一個 `data_gen`；`sen_rx_data_gen_axis_mux[i]`（`data_gen` 的暫存器）為 1 時，packetizer 的輸入改接 `data_gen` 輸出，否則接 `i_sif_axis_*`。 |
| 未定義 | `sen_rx_data_gen_axis_mux = 0`，packetizer 輸入固定為 `i_sif_axis_*`；data_gen 的 APB 回應綁 0。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `SIF_RX_DATA_GEN` | `u_sen_rx_data_gen`（data_gen） | [L1372–L1407](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1372-L1407) |

只有宣告、assign 或 always 的分支：

- `else`：未定義 SIF_RX_DATA_GEN：[L1407–L1427](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1407-L1427)

設定值：

- `SIF_RX_DATA_GEN`：定義於 rfsoc-pynq；未定義於 cpnx100-eth-sensor-bridge、mfp200-eth-sensor-bridge、mipi_cpnx_ref_design、s10_sensor_bridge

### `DATAPATH_WIDTH` / `SIF_RX_WIDTH`

`SIF_RX_WIDTH[i]` 小於 `DATAPATH_WIDTH` 時，`data_gen` 輸出的 tdata / tkeep 高於 `SIF_RX_WIDTH[i]` 的部分補 0。

只有宣告、assign 或 always 的分支：

- `SIF_RX_WIDTH[i] != DATAPATH_WIDTH`：[L1399–L1402](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1399-L1402)

### `SIF_RX_PCK_PATTERNS`

定義時以其值作為每個 sensor RX 的 `PACK_PATTERN_MASKS`，否則全部為 64 位元全 1；傳給 `packetizer_top` 的 `PATTERN_MASK`，只在 `PACKETIZER_ENABLE = 2` 時使用。

只有宣告、assign 或 always 的分支：

- 定義了 `SIF_RX_PCK_PATTERNS`：[L1451–L1453](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1451-L1453)
- `else`：未定義 SIF_RX_PCK_PATTERNS：[L1453–L1455](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1453-L1455)

設定值：

- `SIF_RX_PCK_PATTERNS`：各板級都未定義

### `DISABLE_COE`

決定 `dp_pkt_top` 的 `DIS_COE`（經 `REMOVE_COE` 巨集）：

| 狀態 | `REMOVE_COE` | `dp_pkt_top` 行為 |
|---|---|---|
| 未定義 `SIMULATION` 且定義 `DISABLE_COE` | `1` | COE header 輸入綁 0，header type 的 bit 0 固定為 0（只產生 RoCE 類 header）。 |
| 其他 | `0` | 依 config RAM 選擇 RoCE 或 COE header。 |

只有宣告、assign 或 always 的分支：

- 定義了 `DISABLE_COE`：[L1546–L1548](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1546-L1548)
- `else`：未定義 DISABLE_COE：[L1548–L1550](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1548-L1550)

設定值：

- `DISABLE_COE`：定義於 s10_sensor_bridge（`1`）；未定義於 cpnx100-eth-sensor-bridge、mfp200-eth-sensor-bridge、mipi_cpnx_ref_design、rfsoc-pynq

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `ASSERT_ON` | `assert_sif_input_axis`（axis_checker）、`assert_sif_output_axis`（axis_checker）、`assert_hif_input_axis`（axis_checker）、`assert_hif_output_axis`（axis_checker） | [L1791–L1931](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1791-L1931) |

設定值：

- `ASSERT_ON`：各板級都未定義

## Instance

APB 由 `u_apb_intc` 接到 13 個 instance（不畫）：`u_rx_ls_parser`、`u_bridge_pkt_proc`、`u_ptp_top`、`u_glb_ctrl`、`u_dp_pkt_top`、`rx_parser`、`u_eth_pkt`、`spi_ctrl_inst`、`i2c_ctrl_inst`、`uart_ctrl_inst`、`u_sen_rx_data_gen`、`packetizer_top_inst`、`u_tx_stream_buffer`。

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_rst_gen` | [`reset_gen`](reset_gen/README.md) |  | [L231](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L231-L234) |
| `rx_parser` | [`rx_parser`](rx_parser/README.md) | for `gen_rx_parser`（i<HOST_IF_INST） | [L383](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L383-L397) |
| `u_rx_ls_parser` | [`rx_ls_parser`](rx_ls_parser/README.md) |  | [L466](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L466-L477) |
| `u_sys_init` | [`sys_init`](sys_init/README.md) | `ifdef N_INIT_REG` | [L539](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L539-L541) |
| `u_init_done_sync` | [`data_sync`](lib/data_sync.md) |  | [L583](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L583) |
| `u_apb_intc` | [`apb_intc_top`](lib/apb_intc_top.md) |  | [L619](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L619-L629) |
| `u_ptp_top` | [`ptp_top`](ptp_top/README.md) | `ifndef EXT_PTP` | [L690](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L690-L697) |
| `u_glb_ctrl` | [`glb_ctrl_top`](glb_ctrl_top/README.md) |  | [L776](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L776-L780) |
| `u_eeprom_info` | [`eeprom_info`](eeprom_info/README.md) | `ifdef ENUM_EEPROM` | [L822](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L822-L825) |
| `u_eeprom_ip_addr_vld_sync` | [`data_sync`](lib/data_sync.md) |  | [L886](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L886) |
| `u_eth_pkt` | [`eth_pkt`](eth_pkt/README.md) | for `gen_eth_pkt`（i<HOST_IF_INST） | [L966](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L966-L972) |
| `u_ptp_hif_cdc` | [`streaming_cdc`](lib/streaming_cdc.md) |  | [L1008](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1008-L1012) |
| `u_ptp_apb_cdc` | [`streaming_cdc`](lib/streaming_cdc.md) |  | [L1022](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1022-L1026) |
| `spi_ctrl_inst` | [`spi_ctrl_fsm`](spi_ctrl_fsm/README.md) | `ifdef SPI_INST` | [L1055](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1055-L1060) |
| `i2c_ctrl_inst` | [`i2c_ctrl_fsm`](i2c_ctrl_fsm/README.md) | `ifdef I2C_INST` | [L1105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1105-L1110) |
| `uart_ctrl_inst` | [`uart_ctrl_fsm`](uart_ctrl_fsm/README.md) | `ifdef UART_INST` | [L1137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1137-L1145) |
| `u_axis_sif_rx_buffer` | [`axis_buffer`](lib/axis_buffer.md) | `ifdef BRIDGE_IF_INST`；for `gen_sif_buffer`（m2<BRIDGE_IF_INST） | [L1184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1184-L1191) |
| `u_routing_table` | [`routing_table`](routing_table/README.md) | `ifdef BRIDGE_IF_INST` | [L1227](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1227-L1232) |
| `u_bridge_pkt_proc` | [`bridge_pkt_proc`](bridge_pkt_proc/README.md) | `ifdef BRIDGE_IF_INST` | [L1261](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1261-L1270) |
| `u_sen_rx_data_gen` | [`data_gen`](data_gen/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST`；`ifdef SIF_RX_DATA_GEN`；for `gen_data_gen_inst`（i<SENSOR_RX_IF_INST） | [L1380](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1380-L1382) |
| `packetizer_top_inst` | [`packetizer_top`](packetizer_top/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST`；for `gen_pack_inst`（i<SENSOR_RX_IF_INST） | [L1482](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1482-L1495) |
| `u_dp_pkt_top` | [`dp_pkt_top`](dp_pkt_top/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST` | [L1555](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1555-L1564) |
| `u_sensor_tx_pkt_proc` | [`sensor_tx_pkt_proc`](sensor_tx_pkt_proc/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST` | [L1659](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1659-L1663) |
| `u_tx_stream_buffer` | [`tx_stream_buffer`](tx_stream_buffer/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST`；for `gen_stx_buf`（i<SENSOR_TX_IF_INST） | [L1688](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1688-L1695) |
| `u_pause_gen` | [`pause_gen`](pause_gen/README.md) | `ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST`；for `gen_pause`（i<HOST_IF_INST） | [L1740](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1740-L1742) |
| `assert_sif_input_axis` | [`axis_checker`](lib/axis_checker.md) | `ifdef ASSERT_ON`；`ifdef SENSOR_RX_IF_INST`；for（n0 < SENSOR_RX_IF_INST）；assertion，不畫 | [L1799](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1799-L1811) |
| `assert_sif_output_axis` | [`axis_checker`](lib/axis_checker.md) | `ifdef ASSERT_ON`；`ifdef SENSOR_TX_IF_INST`；for（n2 < SENSOR_TX_IF_INST）；assertion，不畫 | [L1837](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1837-L1849) |
| `assert_hif_input_axis` | [`axis_checker`](lib/axis_checker.md) | `ifdef ASSERT_ON`；for（n1 < HOST_IF_INST）；assertion，不畫 | [L1874](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1874-L1886) |
| `assert_hif_output_axis` | [`axis_checker`](lib/axis_checker.md) | `ifdef ASSERT_ON`；for（n1 < HOST_IF_INST）；assertion，不畫 | [L1904](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1904-L1916) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `rx_parser` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_apb_intc` | `其他（輸出）` | o_apb_paddr 等 5 條 | `o_apb_paddr`、`o_apb_penable`、`o_apb_psel`、`o_apb_pwdata`、`o_apb_pwrite` |
| `rx_parser` | `u_bridge_pkt_proc` | brx_axis_*<br/>＋dest_mac_addr、is_ptp_sync_msg | `brx_axis_tdata`、`brx_axis_tkeep`、`brx_axis_tlast`、`brx_axis_tuser`、`brx_axis_tvalid`、`dest_mac_addr`、`is_ptp_sync_msg` |
| `u_bridge_pkt_proc` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_routing_table` | `u_bridge_pkt_proc` | chk_del_req 等 4 條 | `chk_del_req`、`is_del_req`、`rt_dest_port`、`rt_dest_val` |
| `u_eth_pkt` | `u_bridge_pkt_proc` | del_req_val | `del_req_val` |
| `rx_parser` | `u_sensor_tx_pkt_proc` | stx_axis_*<br/>＋dest_info | `dest_info`、`stx_axis_tdata`、`stx_axis_tkeep`、`stx_axis_tlast`、`stx_axis_tuser`、`stx_axis_tvalid` |
| `u_rx_ls_parser` | `rx_parser` | dev_ip_addr | `dev_ip_addr` |
| `u_rx_ls_parser` | `u_dp_pkt_top` | dev_ip_addr | `dev_ip_addr` |
| `u_dp_pkt_top` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_eeprom_info` | `u_rx_ls_parser` | eeprom_base_ip_addr、enum_data | `eeprom_base_ip_addr`、`enum_data` |
| `u_eeprom_info` | `頂層 glue` | eeprom_crc_err 等 3 條 | `eeprom_crc_err`、`eeprom_dval`、`eeprom_mac_addr` |
| `u_eeprom_info` | `u_eeprom_ip_addr_vld_sync` | eeprom_ip_addr_vld | `eeprom_ip_addr_vld` |
| `u_glb_ctrl` | `頂層 glue` | hsb_ctrl | `hsb_ctrl` |
| `i2c_ctrl_inst` | `其他（輸出）` | o_i2c_scl_en、o_i2c_sda_en | `o_i2c_scl_en`、`o_i2c_sda_en` |
| `i2c_ctrl_inst` | `u_rx_ls_parser` | event_vec | `event_vec` |
| `其他（輸入）` | `u_apb_intc` | apb_prdata 等 3 條 | `apb_prdata`、`apb_pready`、`apb_pserr` |
| `其他（輸入）` | `u_rx_ls_parser` | enum_data 等 3 條 | `enum_data`、`event_vec`、`ptp_nano_sec` |
| `其他（輸入）` | `頂層 glue` | i_enum_vld、i_mac_addr | `i_enum_vld`、`i_mac_addr` |
| `其他（輸入）` | `u_glb_ctrl` | i_gpio | `i_gpio` |
| `i_hif_axis_*（輸入）` | `rx_parser` | i_hif_axis_* | `i_hif_axis_tdata`、`i_hif_axis_tkeep`、`i_hif_axis_tlast`、`i_hif_axis_tuser`、`i_hif_axis_tvalid` |
| `其他（輸入）` | `i2c_ctrl_inst` | i2c_scl_i、i2c_sda_i | `i2c_scl_i`、`i2c_sda_i` |
| `其他（輸入）` | `其他（輸出）` | o_ptp_nanosec | `o_ptp_nanosec` |
| `其他（輸入）` | `u_ptp_hif_cdc` | ptp_nano_sec | `ptp_nano_sec` |
| `其他（輸入）` | `u_ptp_apb_cdc` | ptp_nano_sec | `ptp_nano_sec` |
| `i_sif_axis_*（輸入）` | `u_axis_sif_rx_buffer` | i_sif_axis_* | `i_sif_axis_tdata`、`i_sif_axis_tkeep`、`i_sif_axis_tlast`、`i_sif_axis_tvalid` |
| `i_sif_axis_*（輸入）` | `packetizer_top_inst` | sen_rx_mux_axis_* | `sen_rx_mux_axis_tdata`、`sen_rx_mux_axis_tkeep`、`sen_rx_mux_axis_tlast`、`sen_rx_mux_axis_tuser`、`sen_rx_mux_axis_tvalid` |
| `其他（輸入）` | `spi_ctrl_inst` | spi_sdio_i | `spi_sdio_i` |
| `其他（輸入）` | `uart_ctrl_inst` | i_uart_cts、i_uart_rx | `i_uart_cts`、`i_uart_rx` |
| `rx_parser` | `u_rx_ls_parser` | lsi_axis_* | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid` |
| `u_rx_ls_parser` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_rx_ls_parser` | `u_apb_intc` | APB | `m_apb_m2s` |
| `u_sys_init` | `u_apb_intc` | APB | `m_apb_m2s` |
| `u_eeprom_info` | `u_apb_intc` | APB | `m_apb_m2s` |
| `u_glb_ctrl` | `其他（輸出）` | o_gpio、o_gpio_dir | `o_gpio`、`o_gpio_dir` |
| `u_eth_pkt` | `o_hif_axis_*（輸出）` | o_hif_axis_* | `o_hif_axis_tdata`、`o_hif_axis_tkeep`、`o_hif_axis_tlast`、`o_hif_axis_tuser`、`o_hif_axis_tvalid` |
| `u_bridge_pkt_proc` | `o_sif_axis_*（輸出）` | o_sif_axis_* | `o_sif_axis_tdata`、`o_sif_axis_tkeep`、`o_sif_axis_tlast`、`o_sif_axis_tvalid` |
| `uart_ctrl_inst` | `其他（輸出）` | o_uart_busy 等 3 條 | `o_uart_busy`、`o_uart_rts`、`o_uart_tx` |
| `u_pause_gen` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser`、`tx_axis_tvalid` |
| `u_eth_pkt` | `u_rx_ls_parser` | pkt_inc | `pkt_inc` |
| `packetizer_top_inst` | `u_dp_pkt_top` | pkt_rx_axis_*<br/>＋sif_sof | `pkt_rx_axis_tdata`、`pkt_rx_axis_tkeep`、`pkt_rx_axis_tlast`、`pkt_rx_axis_tuser`、`pkt_rx_axis_tvalid`、`sif_sof` |
| `u_ptp_top` | `u_rx_ls_parser` | hsb_stat 等 4 條 | `hsb_stat`、`pps`、`ptp_nano_sec`、`ptp_sec` |
| `u_ptp_top` | `頂層 glue` | ptp_tx_axis_*<br/>＋ptp_frac_nano_sec | `ptp_frac_nano_sec`、`ptp_tx_axis_tvalid` |
| `u_ptp_top` | `其他（輸出）` | o_ptp_nanosec、o_ptp_sec | `o_ptp_nanosec`、`o_ptp_sec` |
| `u_ptp_top` | `u_ptp_hif_cdc` | ptp_nano_sec、ptp_sec | `ptp_nano_sec`、`ptp_sec` |
| `u_ptp_top` | `u_ptp_apb_cdc` | ptp_nano_sec、ptp_sec | `ptp_nano_sec`、`ptp_sec` |
| `u_ptp_apb_cdc` | `頂層 glue` | ptp_nano_sec_sync_apb 等 3 條 | `ptp_nano_sec_sync_apb`、`ptp_sec_sync_apb`、`ptp_sync_apb_valid` |
| `u_ptp_hif_cdc` | `u_rx_ls_parser` | ptp_nano_sec_sync_hif、ptp_sec_sync_hif | `ptp_nano_sec_sync_hif`、`ptp_sec_sync_hif` |
| `u_ptp_hif_cdc` | `u_dp_pkt_top` | ptp_nano_sec_sync_hif、ptp_sec_sync_hif | `ptp_nano_sec_sync_hif`、`ptp_sec_sync_hif` |
| `rx_parser` | `u_ptp_top` | ptp_rx_axis_* | `ptp_rx_axis_tdata`、`ptp_rx_axis_tkeep`、`ptp_rx_axis_tlast`、`ptp_rx_axis_tuser`、`ptp_rx_axis_tvalid` |
| `u_ptp_hif_cdc` | `頂層 glue` | ptp_sync_hif_valid | `ptp_sync_hif_valid` |
| `u_ptp_top` | `u_eth_pkt` | tx_axis_* | `tx_axis_tdata`、`tx_axis_tkeep`、`tx_axis_tlast`、`tx_axis_tuser` |
| `u_eth_pkt` | `u_ptp_top` | ptp_val | `ptp_val` |
| `u_bridge_pkt_proc` | `u_routing_table` | rt_mac_addr、rt_mac_req | `rt_mac_addr`、`rt_mac_req` |
| `u_sensor_tx_pkt_proc` | `u_tx_stream_buffer` | sbuf_axis_* | `sbuf_axis_tdata`、`sbuf_axis_tkeep`、`sbuf_axis_tlast`、`sbuf_axis_tuser`、`sbuf_axis_tvalid` |
| `u_sen_rx_data_gen` | `packetizer_top_inst` | sen_rx_mux_axis_* | `sen_rx_mux_axis_tdata`、`sen_rx_mux_axis_tkeep`、`sen_rx_mux_axis_tlast`、`sen_rx_mux_axis_tuser`、`sen_rx_mux_axis_tvalid` |
| `u_axis_sif_rx_buffer` | `u_routing_table` | sif_buf_axis_* | `sif_buf_axis_tdata`、`sif_buf_axis_tkeep`、`sif_buf_axis_tlast`、`sif_buf_axis_tvalid` |
| `u_axis_sif_rx_buffer` | `u_bridge_pkt_proc` | sif_buf_axis_* | `sif_buf_axis_tdata`、`sif_buf_axis_tkeep`、`sif_buf_axis_tlast`、`sif_buf_axis_tvalid` |
| `spi_ctrl_inst` | `其他（輸出）` | o_spi_csn 等 4 條 | `o_spi_csn`、`o_spi_oen`、`o_spi_sck`、`o_spi_sdio` |
| `spi_ctrl_inst` | `u_rx_ls_parser` | event_vec | `event_vec` |
| `u_tx_stream_buffer` | `rx_parser` | stx_is_ready | `stx_is_ready` |
| `u_sys_init` | `u_eeprom_info` | sys_init_done | `sys_init_done` |
| `u_tx_stream_buffer` | `o_sif_axis_*（輸出）` | o_sif_axis_* | `o_sif_axis_tdata`、`o_sif_axis_tkeep`、`o_sif_axis_tlast`、`o_sif_axis_tuser`、`o_sif_axis_tvalid` |
| `u_tx_stream_buffer` | `u_pause_gen` | tx_pause_quanta | `tx_pause_quanta` |
| `u_tx_stream_buffer` | `頂層 glue` | tx_pause_req | `tx_pause_req` |
| `uart_ctrl_inst` | `u_rx_ls_parser` | event_vec | `event_vec` |
| `頂層 glue` | `rx_parser` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_rx_ls_parser` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_ptp_top` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_dp_pkt_top` | dev_mac_addr | `dev_mac_addr` |
| `頂層 glue` | `u_pause_gen` | dev_mac_addr、host_pause_req | `dev_mac_addr`、`host_pause_req` |
| `頂層 glue` | `其他（輸出）` | i_ptp_sec、o_init_done | `i_ptp_sec`、`o_init_done` |
| `頂層 glue` | `u_init_done_sync` | init_done | `init_done` |

</details>

## 埠

<details><summary>71 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_sys_rst` | 輸入 | 1 |
| `i_apb_clk` | 輸入 | 1 |
| `o_apb_rst` | 輸出 | 1 |
| `o_apb_psel` | 輸出 | `[`REG_INST-1:0]` |
| `o_apb_penable` | 輸出 | 1 |
| `o_apb_paddr` | 輸出 | `[31:0]` |
| `o_apb_pwdata` | 輸出 | `[31:0]` |
| `o_apb_pwrite` | 輸出 | 1 |
| `i_apb_pready` | 輸入 | `[`REG_INST-1:0]` |
| `i_apb_prdata` | 輸入 | `[31:0]` |
| `i_apb_pserr` | 輸入 | `[`REG_INST-1:0]` |
| `i_mac_addr` | 輸入 | `[47:0]` |
| `i_board_sn` | 輸入 | `[55:0]` |
| `i_enum_vld` | 輸入 | 1 |
| `o_init_done` | 輸出 | 1 |
| `i_sif_rx_clk` | 輸入 | `[`SENSOR_RX_IF_INST-1:0]` |
| `o_sif_rx_rst` | 輸出 | `[`SENSOR_RX_IF_INST-1:0]` |
| `i_sif_axis_tvalid` | 輸入 | `[`SENSOR_RX_IF_INST-1:0]` |
| `i_sif_axis_tlast` | 輸入 | `[`SENSOR_RX_IF_INST-1:0]` |
| `i_sif_axis_tdata` | 輸入 | `[`DATAPATH_WIDTH-1:0]` |
| `i_sif_axis_tkeep` | 輸入 | `[`DATAKEEP_WIDTH-1:0]` |
| `i_sif_axis_tuser` | 輸入 | `[`DATAUSER_WIDTH-1:0]` |
| `o_sif_axis_tready` | 輸出 | `[`SENSOR_RX_IF_INST-1:0]` |
| `i_sif_tx_clk` | 輸入 | `[`SENSOR_TX_IF_INST-1:0]` |
| `o_sif_tx_rst` | 輸出 | `[`SENSOR_TX_IF_INST-1:0]` |
| `o_sif_axis_tvalid` | 輸出 | `[`SENSOR_TX_IF_INST-1:0]` |
| `o_sif_axis_tlast` | 輸出 | `[`SENSOR_TX_IF_INST-1:0]` |
| `o_sif_axis_tdata` | 輸出 | `[`DATAPATH_WIDTH-1:0]` |
| `o_sif_axis_tkeep` | 輸出 | `[`DATAKEEP_WIDTH-1:0]` |
| `o_sif_axis_tuser` | 輸出 | `[`DATAUSER_WIDTH-1:0]` |
| `i_sif_axis_tready` | 輸入 | `[`SENSOR_TX_IF_INST-1:0]` |
| `i_sif_event` | 輸入 | `[15:0]` |
| `i_hif_clk` | 輸入 | 1 |
| `o_hif_rst` | 輸出 | 1 |
| `i_hif_axis_tvalid` | 輸入 | `[`HOST_IF_INST-1:0]` |
| `i_hif_axis_tlast` | 輸入 | `[`HOST_IF_INST-1:0]` |
| `i_hif_axis_tdata` | 輸入 | `[`HOST_WIDTH-1:0]` |
| `i_hif_axis_tkeep` | 輸入 | `[`HOSTKEEP_WIDTH-1:0]` |
| `i_hif_axis_tuser` | 輸入 | `[`HOSTUSER_WIDTH-1:0]` |
| `o_hif_axis_tready` | 輸出 | `[`HOST_IF_INST-1:0]` |
| `o_hif_axis_tvalid` | 輸出 | `[`HOST_IF_INST-1:0]` |
| `o_hif_axis_tlast` | 輸出 | `[`HOST_IF_INST-1:0]` |
| `o_hif_axis_tdata` | 輸出 | `[`HOST_WIDTH-1:0]` |
| `o_hif_axis_tkeep` | 輸出 | `[`HOSTKEEP_WIDTH-1:0]` |
| `o_hif_axis_tuser` | 輸出 | `[`HOSTUSER_WIDTH-1:0]` |
| `i_hif_axis_tready` | 輸入 | `[`HOST_IF_INST-1:0]` |
| `o_spi_csn` | 輸出 | `[`SPI_INST-1:0]` |
| `o_spi_sck` | 輸出 | `[`SPI_INST-1:0]` |
| `i_spi_sdio` | 輸入 | `[3:0]` |
| `o_spi_sdio` | 輸出 | `[3:0]` |
| `o_spi_oen` | 輸出 | `[3:0]` |
| `i_i2c_scl` | 輸入 | `[`I2C_INST-1:0]` |
| `i_i2c_sda` | 輸入 | `[`I2C_INST-1:0]` |
| `o_i2c_scl_en` | 輸出 | `[`I2C_INST-1:0]` |
| `o_i2c_sda_en` | 輸出 | `[`I2C_INST-1:0]` |
| `o_uart_tx` | 輸出 | 1 |
| `i_uart_rx` | 輸入 | 1 |
| `o_uart_busy` | 輸出 | 1 |
| `i_uart_cts` | 輸入 | 1 |
| `o_uart_rts` | 輸出 | 1 |
| `i_gpio` | 輸入 | `[`GPIO_INST-1:0]` |
| `o_gpio` | 輸出 | `[`GPIO_INST-1:0]` |
| `o_gpio_dir` | 輸出 | `[`GPIO_INST-1:0]` |
| `o_sw_sys_rst` | 輸出 | 1 |
| `o_sw_sen_rst` | 輸出 | `[31:0]` |
| `i_ptp_clk` | 輸入 | 1 |
| `o_ptp_rst` | 輸出 | 1 |
| `o_ptp_sec` | 輸出 | `[47:0]` |
| `o_ptp_nanosec` | 輸出 | `[31:0]` |
| `i_ptp_sec` | 輸出 | `[47:0]` |
| `i_ptp_nanosec` | 輸入 | `[31:0]` |

</details>
