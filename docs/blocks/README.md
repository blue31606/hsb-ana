# `HOLOLINK_top`

## 功能綜觀

Holoscan Sensor Bridge IP 的頂層。一邊是 `HOST_IF_INST` 個 host 乙太網路埠（AXIS，`i_hif_axis_*` / `o_hif_axis_*`），另一邊是感測器介面（sensor RX、sensor TX）與周邊（SPI、I2C、UART、GPIO）。

資料與控制分成幾條路徑：

| 路徑 | 方向 | 經過的子區塊 |
|---|---|---|
| 感測器資料上傳 | sensor RX → host | （`data_gen`）→ `packetizer_top` → `dp_pkt_top` → `eth_pkt` |
| 感測器資料下傳 | host → sensor TX | `rx_parser` → `sensor_tx_pkt_proc` → `tx_stream_buffer`；`pause_gen` 依 buffer 水位送 PAUSE |
| 控制平面 | host ↔ 暫存器 | `rx_parser` → `rx_ls_parser`（ECB 讀寫、ARP / ping、BOOTP、事件）→ `apb_intc_top` → 各模組 APB 暫存器；回應經 `eth_pkt` |
| 時間同步 | host ↔ PTP | `rx_parser` → `ptp_top` → `eth_pkt`；PTP 時間經 `streaming_cdc` 送到 host 與 APB 時脈 |
| Bridge 模式 | 封包轉送 | 定義 `BRIDGE_IF_INST` 時改用 `bridge_pkt_proc` / `routing_table`，取代 packetizer 與 sensor TX 路徑 |

開機時 `reset_gen` 產生各時脈域的 reset，`sys_init` 依表寫入初始暫存器，`eeprom_info` 讀出 MAC / IP 等板級資訊；兩者都完成後 `init_done` 拉高，host 輸入才開始被接收。哪些子區塊存在由 `HOLOLINK_def.svh` 的巨集決定（見「條件分支」）。

## 方塊圖

[![HOLOLINK_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_rst_gen` | [`reset_gen`](reset_gen/README.md) | 產生各時脈域的同步 reset。 |
| `rx_parser` | [`rx_parser`](rx_parser/README.md) | 每個 host 埠一份，解析從 host 收到的封包並分流。 |
| `u_rx_ls_parser` | [`rx_ls_parser`](rx_ls_parser/README.md) | 控制平面（low-speed）封包處理。 |
| `u_sys_init` | [`sys_init`](sys_init/README.md) | 開機時的暫存器初始化。 |
| `u_init_done_sync` | [`data_sync`](lib/data_sync.md) | 把 APB 時脈下的 `init_done` 同步到 HIF 時脈（`init_done_hif_clk`）。 |
| `u_apb_intc` | [`apb_intc_top`](lib/apb_intc_top.md) | APB 互連。 |
| `u_ptp_top` | [`ptp_top`](ptp_top/README.md) | IEEE 1588 PTP 時鐘。 |
| `u_glb_ctrl` | [`glb_ctrl_top`](glb_ctrl_top/README.md) | 全域控制、狀態暫存器與 GPIO。 |
| `u_eeprom_info` | [`eeprom_info`](eeprom_info/README.md) | 開機時經 I2C 讀取板上 EEPROM，取得 MAC 位址、序號、base IP 等板級資訊，並檢查 CRC。 |
| `u_eeprom_ip_addr_vld_sync` | [`data_sync`](lib/data_sync.md) | 把 EEPROM 讀出的 IP 位址有效旗標從 APB 時脈同步到 HIF 時脈，送給 `rx_ls_parser`。 |
| `u_eth_pkt` | [`eth_pkt`](eth_pkt/README.md) | 每個 host 埠一份，把所有要送往 host 的封包來源以優先順序仲裁成一條輸出串流… |
| `u_ptp_hif_cdc` | [`streaming_cdc`](lib/streaming_cdc.md) | 把 PTP 時間（秒 + 奈秒，80 位元）從 PTP 時脈連續搬到 HIF 時脈… |
| `u_ptp_apb_cdc` | [`streaming_cdc`](lib/streaming_cdc.md) | 把 PTP 時間從 PTP 時脈連續搬到 APB 時脈，供頂層邏輯與 APB 時脈下的模組使用。 |
| `spi_ctrl_inst` | [`spi_ctrl_fsm`](spi_ctrl_fsm/README.md) | SPI 主控制器。 |
| `i2c_ctrl_inst` | [`i2c_ctrl_fsm`](i2c_ctrl_fsm/README.md) | I2C 主控制器。 |
| `uart_ctrl_inst` | [`uart_ctrl_fsm`](uart_ctrl_fsm/README.md) | UART 控制器，含收發 FIFO 與流量控制（CTS / RTS） |
| `u_axis_sif_rx_buffer` | [`axis_buffer`](lib/axis_buffer.md) | Bridge 模式下每個感測器介面一份的輸入緩衝… |
| `u_routing_table` | [`routing_table`](routing_table/README.md) | Bridge 模式的 MAC 位址表。 |
| `u_bridge_pkt_proc` | [`bridge_pkt_proc`](bridge_pkt_proc/README.md) | Bridge 模式的封包轉送：把感測器介面收到的封包送往 host 埠、把 host 收到的封包送往感測器介面… |
| `u_sen_rx_data_gen` | [`data_gen`](data_gen/README.md) | 每個 sensor RX 一份的測試資料產生器（PRBS 等）。 |
| `packetizer_top_inst` | [`packetizer_top`](packetizer_top/README.md) | 每個 sensor RX 一份。 |
| `u_dp_pkt_top` | [`dp_pkt_top`](dp_pkt_top/README.md) | 感測器資料的封包化。 |
| `u_sensor_tx_pkt_proc` | [`sensor_tx_pkt_proc`](sensor_tx_pkt_proc/README.md) | host 往 sensor TX 的資料前處理：去掉封包 header 與 ICRC，依目的 QP 分到對應的 sensor TX 通道。 |
| `u_tx_stream_buffer` | [`tx_stream_buffer`](tx_stream_buffer/README.md) | 每個 sensor TX 一份的輸出緩衝：從 HIF 時脈跨到感測器時脈，預填到 almost-full 後開始送出 |
| `u_pause_gen` | [`pause_gen`](pause_gen/README.md) | 每個 host 埠一份，在 `tx_stream_buffer` 要求時產生乙太網路 PAUSE 封包，送往 `eth_pkt`。 |
| 本層邏輯：頂層 glue | — | 頂層自己的 always / assign… |

### `u_rst_gen`（reset_gen）

產生各時脈域的同步 reset。輸入是非同步的系統 reset 與軟體 reset（`i_cfg_rst`），對 HIF、APB、PTP 與每個 sensor RX / TX 時脈各產生一個在該時脈下解除的 reset。

### `rx_parser`（rx_parser）

每個 host 埠一份，解析從 host 收到的封包並分流。依 Ethernet / IP / UDP / RoCE 欄位把封包送往：控制平面（`rx_ls_parser`）、PTP（`ptp_top`）、sensor TX（`sensor_tx_pkt_proc`）、bridge（`bridge_pkt_proc`）；RoCE ACK 送往 `eth_pkt`。`stx_is_ready` 為 0 時不接收 sensor TX 資料。

### `u_rx_ls_parser`（rx_ls_parser）

控制平面（low-speed）封包處理。處理 ECB 暫存器讀寫（成為 APB master 1 存取全部暫存器）、ARP / ICMP ping、BOOTP、周邊事件通知，回應封包送往 `eth_pkt`；也輸出本機 IP 位址 `dev_ip_addr` 給 `rx_parser` 與 `dp_pkt_top`。

### `u_sys_init`（sys_init）

開機時的暫存器初始化。依 `init_reg` 表以 APB master 寫入 `N_INIT_REG` 筆暫存器，完成後 `sys_init_done` 拉高。

### `u_init_done_sync`（data_sync）

把 APB 時脈下的 `init_done` 同步到 HIF 時脈（`init_done_hif_clk`）。它為 0 時 `o_hif_axis_tready` 為 0，`rx_parser` 的輸入 `tvalid` 也被遮掉，host 封包不被接收。

### `u_apb_intc`（apb_intc_top）

APB 互連。把各 APB master（ECB 的 `rx_ls_parser`、`sys_init`、`eeprom_info`）的存取，依位址分到各模組的暫存器：全域控制、周邊、PTP、每個 host 埠、每個 sensor RX / TX，以及頂層的使用者 APB 埠。

### `u_ptp_top`（ptp_top）

IEEE 1588 PTP 時鐘。從 `rx_parser` 收 PTP 封包、經 `eth_pkt` 送出 PTP 封包，維護秒與奈秒時間（`ptp_sec`、`ptp_nano_sec`）並輸出到頂層。只在未定義 `EXT_PTP` 時存在。

### `u_glb_ctrl`（glb_ctrl_top）

全域控制、狀態暫存器與 GPIO。輸出全域控制字 `hsb_ctrl` 給頂層邏輯，狀態字含 UUID；GPIO 的輸出值與方向也由它的暫存器設定。

### `u_eeprom_info`（eeprom_info）

開機時經 I2C 讀取板上 EEPROM，取得 MAC 位址、序號、base IP 等板級資訊，並檢查 CRC。讀取在 `sys_init_done` 之後進行，使用 APB master 2。只在定義 `ENUM_EEPROM` 時存在。

### `u_eeprom_ip_addr_vld_sync`（data_sync）

把 EEPROM 讀出的 IP 位址有效旗標從 APB 時脈同步到 HIF 時脈，送給 `rx_ls_parser`。

### `u_eth_pkt`（eth_pkt）

每個 host 埠一份，把所有要送往 host 的封包來源以優先順序仲裁成一條輸出串流：感測器資料（`dp_pkt_top`）、PTP、RoCE ACK、控制平面回應、PAUSE、bridge。可選擇插入 VLAN tag，並輸出送出封包計數與 PTP 送出通知。

### `u_ptp_hif_cdc`（streaming_cdc）

把 PTP 時間（秒 + 奈秒，80 位元）從 PTP 時脈連續搬到 HIF 時脈，給 `dp_pkt_top`（frame 時間戳）與 `rx_ls_parser` 使用。

### `u_ptp_apb_cdc`（streaming_cdc）

把 PTP 時間從 PTP 時脈連續搬到 APB 時脈，供頂層邏輯與 APB 時脈下的模組使用。

### `spi_ctrl_inst`（spi_ctrl_fsm）

SPI 主控制器。軟體經 APB 寫入命令與資料緩衝，由它產生 SPI 交易；完成時送事件給 `rx_ls_parser`。只在定義 `SPI_INST` 時存在。

### `i2c_ctrl_inst`（i2c_ctrl_fsm）

I2C 主控制器。軟體經 APB 寫入命令與資料緩衝，由它產生 I2C 交易；完成時送事件給 `rx_ls_parser`。只在定義 `I2C_INST` 時存在。

### `uart_ctrl_inst`（uart_ctrl_fsm）

UART 控制器，含收發 FIFO 與流量控制（CTS / RTS）；事件送給 `rx_ls_parser`。只在定義 `UART_INST` 時存在。

### `u_axis_sif_rx_buffer`（axis_buffer）

Bridge 模式下每個感測器介面一份的輸入緩衝：把感測器時脈、`SIF_RX_WIDTH` 寬的串流轉成 HIF 時脈、`HOST_WIDTH` 寬，存滿完整封包才送出（`WAIT2SEND = 1`）。

### `u_routing_table`（routing_table）

Bridge 模式的 MAC 位址表。記錄每個 MAC 位址屬於哪個 host 埠或感測器介面，供 `bridge_pkt_proc` 查詢轉送目的地。

### `u_bridge_pkt_proc`（bridge_pkt_proc）

Bridge 模式的封包轉送：把感測器介面收到的封包送往 host 埠、把 host 收到的封包送往感測器介面，目的地由 `routing_table` 查表決定。

### `u_sen_rx_data_gen`（data_gen）

每個 sensor RX 一份的測試資料產生器（PRBS 等）。暫存器選擇時，`packetizer_top` 的輸入由感測器改接到它。只在定義 `SIF_RX_DATA_GEN` 時存在。

### `packetizer_top_inst`（packetizer_top）

每個 sensor RX 一份。把感測器串流在位元層級重新排列、分到一或多個 Virtual Port，並從感測器時脈跨到 HIF 時脈；同時輸出 frame 開始脈衝 `sif_sof`。

### `u_dp_pkt_top`（dp_pkt_top）

感測器資料的封包化。把所有 Virtual Port 的資料切成 RoCEv2（或 1722B CoE）封包，加上 Ethernet / IP / UDP / BTH 等 header 與 ICRC，依 config RAM 決定目的 host 與 buffer；frame 結束時另送 metadata 封包。

### `u_sensor_tx_pkt_proc`（sensor_tx_pkt_proc）

host 往 sensor TX 的資料前處理：去掉封包 header 與 ICRC，依目的 QP 分到對應的 sensor TX 通道。

### `u_tx_stream_buffer`（tx_stream_buffer）

每個 sensor TX 一份的輸出緩衝：從 HIF 時脈跨到感測器時脈，預填到 almost-full 後開始送出；依水位產生 PAUSE 請求與 `stx_is_ready`。

### `u_pause_gen`（pause_gen）

每個 host 埠一份，在 `tx_stream_buffer` 要求時產生乙太網路 PAUSE 封包，送往 `eth_pkt`。

### 本層邏輯：頂層 glue

頂層自己的 always / assign：`init_done` 閘控（初始化完成前擋住部分輸出）、裝置 MAC / IP 位址的組合，以及把各 SIF TX 的 pause 請求合併成每個 host 埠一個。

## 運作機制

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

### 匯流排多工

| | 選中的匯流排 | 未選中的匯流排 |
|---|---|---|
| SPI | 驅動 CS、SCK、SDIO | CS = 1、SCK = 0、SDIO 不驅動 |
| I2C | SCL / SDA 由控制器驅動 | `*_en = 1`（釋放，open-drain 拉高） |

一次只能使用一組匯流排。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `REG_INST`

| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 頂層有 `o_apb_psel[N-1:0]` 等 APB 埠，內部 APB 匯流排接出給使用者的 N 個 register 區塊；`NUM_REG_INST = N`。 |
| 未定義 | 沒有這組埠，內部回應 `pready / prdata / pserr` 綁 0；`NUM_REG_INST = 0`。 |

只改變本模組自己邏輯的條件：定義了 `REG_INST`、`else`：未定義 REG_INST。

設定值：

- `REG_INST`：定義於 cpnx100-eth-sensor-bridge（`8`）、mfp200-eth-sensor-bridge（`1`）、mipi_cpnx_ref_design（`8`）、rfsoc-pynq（`8`）、s10_sensor_bridge（`8`）

### `ENUM_EEPROM`

| 狀態 | RTL 行為 |
|---|---|
| 定義 | 產生 `eeprom_info`：開機後經 I2C 讀 EEPROM，提供 MAC 位址、board 版本 / 序號、base IP 與 CRC 檢查結果；APB master 2 由它使用。 |
| 未定義 | 頂層多出 `i_mac_addr`、`i_board_sn`、`i_enum_vld` 三個輸入；`dev_mac_addr` 直接由 `i_mac_addr` 打一拍，序號取 `i_board_sn`，base IP 為 0，`eeprom_ip_addr_vld = 0`。 |

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `ENUM_EEPROM` | `u_eeprom_info`（eeprom_info） |

只改變本模組自己邏輯的條件：未定義 `ENUM_EEPROM`、`else`：未定義 ENUM_EEPROM。

設定值：

- `ENUM_EEPROM`：定義於 cpnx100-eth-sensor-bridge、mfp200-eth-sensor-bridge、mipi_cpnx_ref_design、s10_sensor_bridge；未定義於 rfsoc-pynq

### `SENSOR_RX_IF_INST`

| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 頂層有 N 組 sensor RX 埠；產生 N 個 `packetizer_top`、`dp_pkt_top`，以及（定義 `SIF_RX_DATA_GEN` 時）N 個 `data_gen`；`reset_gen` 產生 N 個 `o_sif_rx_rst`。 |
| 未定義 | `NUM_SENSOR_RX = 1` 作為宣告寬度，`sif_rx_clk = 0`；不產生 packetizer / dp_pkt，`dp_axis_*` 全為 0，sensor RX 與 config RAM 的 APB 回應為 0。 |

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `SENSOR_RX_IF_INST` | `u_sen_rx_data_gen`（data_gen） |
| 定義了 `SENSOR_RX_IF_INST` | `packetizer_top_inst`（packetizer_top）、`u_dp_pkt_top`（dp_pkt_top） |
| 定義了 `SENSOR_RX_IF_INST` | `assert_sif_input_axis`（axis_checker） |

只改變本模組自己邏輯的條件：定義了 `SENSOR_RX_IF_INST`、`else`：未定義 SENSOR_RX_IF_INST。

設定值：

- `SENSOR_RX_IF_INST`：定義於 cpnx100-eth-sensor-bridge（`3`）、mfp200-eth-sensor-bridge（`2`）、mipi_cpnx_ref_design（`2`）、rfsoc-pynq（`4`）、s10_sensor_bridge（`1`）

### `SENSOR_TX_IF_INST`

| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 頂層有 N 組 sensor TX 埠；產生 `sensor_tx_pkt_proc`、N 個 `tx_stream_buffer` 與 `pause_gen`；`rx_parser` 的 `N_QP = N`，`stx_is_ready` 來自 `tx_stream_buffer`。 |
| 未定義 | `NUM_SENSOR_TX = 0`、`stx_is_ready = 1`；pause 輸出與 sensor TX 的 APB 回應綁 0。 |

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `SENSOR_TX_IF_INST` | `u_sensor_tx_pkt_proc`（sensor_tx_pkt_proc）、`u_tx_stream_buffer`（tx_stream_buffer）、`u_pause_gen`（pause_gen） |
| 定義了 `SENSOR_TX_IF_INST` | `assert_sif_output_axis`（axis_checker） |

只改變本模組自己邏輯的條件：定義了 `SENSOR_TX_IF_INST`、`else`：未定義 SENSOR_TX_IF_INST。

設定值：

- `SENSOR_TX_IF_INST`：定義於 cpnx100-eth-sensor-bridge（`1`）、rfsoc-pynq（`4`）、s10_sensor_bridge（`1`）；未定義於 mfp200-eth-sensor-bridge、mipi_cpnx_ref_design

### `SPI_INST`

定義時產生 `spi_ctrl_fsm`（`PERI_RAM_DEPTH` 有定義時傳入 `RAM_DEPTH`）並接出 SPI 埠；未定義時該 APB 位置的 `pready / prdata / pserr` 綁 0。

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `SPI_INST` | `spi_ctrl_inst`（spi_ctrl_fsm） |

只改變本模組自己邏輯的條件：定義了 `SPI_INST`、`else`：未定義 SPI_INST。

設定值：

- `SPI_INST`：定義於 cpnx100-eth-sensor-bridge（`2`）、mfp200-eth-sensor-bridge（`1`）、mipi_cpnx_ref_design（`1`）、rfsoc-pynq（`1`）、s10_sensor_bridge（`2`）

### `I2C_INST`

定義時產生 `i2c_ctrl_fsm`（`PERI_RAM_DEPTH` 有定義時傳入 `RAM_DEPTH`）並接出 I2C 埠；未定義時該 APB 位置的回應綁 0。

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `I2C_INST` | `i2c_ctrl_inst`（i2c_ctrl_fsm） |

只改變本模組自己邏輯的條件：定義了 `I2C_INST`、`else`：未定義 I2C_INST。

設定值：

- `I2C_INST`：定義於 cpnx100-eth-sensor-bridge（`4`）、mfp200-eth-sensor-bridge（`3`）、mipi_cpnx_ref_design（`4`）、rfsoc-pynq（`1`）、s10_sensor_bridge（`2`）

### `UART_INST`

定義時產生 `uart_ctrl_fsm` 並接出 UART 埠；未定義時該 APB 位置的回應綁 0。

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `UART_INST` | `uart_ctrl_inst`（uart_ctrl_fsm） |

只改變本模組自己邏輯的條件：定義了 `UART_INST`、`else`：未定義 UART_INST。

設定值：

- `UART_INST`：定義於 cpnx100-eth-sensor-bridge（`1`）；未定義於 mfp200-eth-sensor-bridge、mipi_cpnx_ref_design、rfsoc-pynq、s10_sensor_bridge

### `EXT_PTP`

| 狀態 | RTL 行為 |
|---|---|
| 未定義 | 產生 `ptp_top`：內部 PTP 時鐘，頂層輸出 `o_ptp_sec`、`o_ptp_nanosec`、`o_pps`；PTP 封包經 `ptp_tx_axis_*` 送出。 |
| 定義 | 不產生 `ptp_top`；頂層改為輸入 `i_ptp_sec`、`i_ptp_nanosec`，直接作為內部時間；`ptp_frac_nano_sec = 0`；`pps` 由 `i_ptp_sec[0]` 變化產生一拍脈衝；PTP TX 與其 APB 回應綁 0。 |

| 條件 | 產生的子區塊 |
|---|---|
| 未定義 `EXT_PTP` | `u_ptp_top`（ptp_top） |

只改變本模組自己邏輯的條件：未定義 `EXT_PTP`、`else`：定義了 EXT_PTP。

設定值：

- `EXT_PTP`：各板級都未定義

### `SYNC_CLK_HIF_APB`

定義時 `localparam SYNC_CLK_HIF_APB = 1`，否則 0；傳給 `dp_pkt_top` 的 `SYNC_CLK`，表示 host 時脈與 APB 時脈同源。

只改變本模組自己邏輯的條件：定義了 `SYNC_CLK_HIF_APB`、`else`：未定義 SYNC_CLK_HIF_APB。

設定值：

- `SYNC_CLK_HIF_APB`：各板級都未定義

### `SYNC_CLK_HIF_PTP`

定義時 `localparam SYNC_CLK_HIF_PTP = 1`，否則 0，表示 host 時脈與 PTP 時脈同源。

只改變本模組自己邏輯的條件：定義了 `SYNC_CLK_HIF_PTP`、`else`：未定義 SYNC_CLK_HIF_PTP。

設定值：

- `SYNC_CLK_HIF_PTP`：各板級都未定義

### `DISABLE_VLAN`

定義時 `localparam VLAN_DISABLE = 1`，否則 0；傳給每個 `rx_parser` 與 `eth_pkt` 的 `VLAN_DISABLE`（各值的行為見這兩個模組頁）。

只改變本模組自己邏輯的條件：定義了 `DISABLE_VLAN`、`else`：未定義 DISABLE_VLAN。

設定值：

- `DISABLE_VLAN`：各板級都未定義

### `SIF_TX_ROCE_RC_ENABLE`

定義時傳給 `rx_parser` `ENABLE_ROCE_ACK = 1`（產生 `roce_ack`），否則不傳入、使用預設 0。

只改變本模組自己邏輯的條件：定義了 `SIF_TX_ROCE_RC_ENABLE`。

設定值：

- `SIF_TX_ROCE_RC_ENABLE`：各板級都未定義

### `N_INIT_REG`

| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 產生 `sys_init`：開機後依 `init_reg` 表經 APB master 1 寫入 N 筆暫存器，完成後 `sys_init_done = 1`。 |
| 未定義 | APB master 1 綁 0；`sys_init_done` 在 APB reset 解除後下一拍就變 1。 |

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `N_INIT_REG` | `u_sys_init`（sys_init） |

只改變本模組自己邏輯的條件：`else`：未定義 N_INIT_REG。

設定值：

- `N_INIT_REG`：定義於 cpnx100-eth-sensor-bridge（`22`）、mfp200-eth-sensor-bridge（`1`）、mipi_cpnx_ref_design（`16`）、rfsoc-pynq（`1`）、s10_sensor_bridge（`2`）

### `BRIDGE_IF_INST`

| 狀態 | RTL 行為 |
|---|---|
| 定義 | Bridge 模式：產生 `axis_buffer`（sensor RX 緩衝）、`routing_table`、`bridge_pkt_proc`，sensor 介面與 host 之間做封包轉送；不產生 `data_gen`、`packetizer_top`、`dp_pkt_top`、sensor TX 路徑；`ptp_tx_axis_tvalid_gated = 0`。 |
| 未定義 | 一般模式：sensor RX 走 packetizer → dp_pkt，sensor TX 走 `sensor_tx_pkt_proc` → `tx_stream_buffer`；bridge 輸出 `btx_axis_*` 綁 0、`brx_axis_tready = 1`；PTP TX 只接到 host 0。 |

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `BRIDGE_IF_INST` | `u_axis_sif_rx_buffer`（axis_buffer）、`u_routing_table`（routing_table）、`u_bridge_pkt_proc`（bridge_pkt_proc） |
| 未定義 `BRIDGE_IF_INST` | `u_sen_rx_data_gen`（data_gen） |
| 未定義 `BRIDGE_IF_INST` | `packetizer_top_inst`（packetizer_top）、`u_dp_pkt_top`（dp_pkt_top） |
| 未定義 `BRIDGE_IF_INST` | `u_sensor_tx_pkt_proc`（sensor_tx_pkt_proc）、`u_tx_stream_buffer`（tx_stream_buffer）、`u_pause_gen`（pause_gen） |

只改變本模組自己邏輯的條件：定義了 `BRIDGE_IF_INST`、`else`：未定義 BRIDGE_IF_INST、`else`：定義了 BRIDGE_IF_INST。

設定值：

- `BRIDGE_IF_INST`：各板級都未定義

### `PERI_RAM_DEPTH`

定義時把值傳給 `spi_ctrl_fsm` / `i2c_ctrl_fsm` 的 `RAM_DEPTH`；未定義時兩者使用各自的預設深度。

只改變本模組自己邏輯的條件：定義了 `PERI_RAM_DEPTH`。

設定值：

- `PERI_RAM_DEPTH`：各板級都未定義

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只改變本模組自己邏輯的條件：定義了 `SIMULATION`、`else`：未定義 SIMULATION、未定義 `SIMULATION`、`else`：定義了 SIMULATION。

設定值：

- `SIMULATION`：各板級都未定義

### `SIF_RX_DATA_GEN`

| 狀態 | RTL 行為 |
|---|---|
| 定義 | 每個 sensor RX 產生一個 `data_gen`；`sen_rx_data_gen_axis_mux[i]`（`data_gen` 的暫存器）為 1 時，packetizer 的輸入改接 `data_gen` 輸出，否則接 `i_sif_axis_*`。 |
| 未定義 | `sen_rx_data_gen_axis_mux = 0`，packetizer 輸入固定為 `i_sif_axis_*`；data_gen 的 APB 回應綁 0。 |

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `SIF_RX_DATA_GEN` | `u_sen_rx_data_gen`（data_gen） |

只改變本模組自己邏輯的條件：`else`：未定義 SIF_RX_DATA_GEN。

設定值：

- `SIF_RX_DATA_GEN`：定義於 rfsoc-pynq；未定義於 cpnx100-eth-sensor-bridge、mfp200-eth-sensor-bridge、mipi_cpnx_ref_design、s10_sensor_bridge

### `DATAPATH_WIDTH` / `SIF_RX_WIDTH`

`SIF_RX_WIDTH[i]` 小於 `DATAPATH_WIDTH` 時，`data_gen` 輸出的 tdata / tkeep 高於 `SIF_RX_WIDTH[i]` 的部分補 0。

只改變本模組自己邏輯的條件：`SIF_RX_WIDTH[i] != DATAPATH_WIDTH`。

### `SIF_RX_PCK_PATTERNS`

定義時以其值作為每個 sensor RX 的 `PACK_PATTERN_MASKS`，否則全部為 64 位元全 1；傳給 `packetizer_top` 的 `PATTERN_MASK`，只在 `PACKETIZER_ENABLE = 2` 時使用。

只改變本模組自己邏輯的條件：定義了 `SIF_RX_PCK_PATTERNS`、`else`：未定義 SIF_RX_PCK_PATTERNS。

設定值：

- `SIF_RX_PCK_PATTERNS`：各板級都未定義

### `DISABLE_COE`

決定 `dp_pkt_top` 的 `DIS_COE`（經 `REMOVE_COE` 巨集）：

| 狀態 | `REMOVE_COE` | `dp_pkt_top` 行為 |
|---|---|---|
| 未定義 `SIMULATION` 且定義 `DISABLE_COE` | `1` | COE header 輸入綁 0，header type 的 bit 0 固定為 0（只產生 RoCE 類 header）。 |
| 其他 | `0` | 依 config RAM 選擇 RoCE 或 COE header。 |

只改變本模組自己邏輯的條件：定義了 `DISABLE_COE`、`else`：未定義 DISABLE_COE。

設定值：

- `DISABLE_COE`：定義於 s10_sensor_bridge（`1`）；未定義於 cpnx100-eth-sensor-bridge、mfp200-eth-sensor-bridge、mipi_cpnx_ref_design、rfsoc-pynq

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `ASSERT_ON` | `assert_sif_input_axis`（axis_checker）、`assert_sif_output_axis`（axis_checker）、`assert_hif_input_axis`（axis_checker）、`assert_hif_output_axis`（axis_checker） |

設定值：

- `ASSERT_ON`：各板級都未定義
