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

原始碼：[`fpga/nv_hsb_ip/top/HOLOLINK_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv)（1934 行）。分類：封包資料路徑。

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
| 本層邏輯「頂層 glue」 | — | 頂層自己的 always / assign… |

### `u_rst_gen`（reset_gen）

產生各時脈域的同步 reset。輸入是非同步的系統 reset 與軟體 reset（`i_cfg_rst`），對 HIF、APB、PTP 與每個 sensor RX / TX 時脈各產生一個在該時脈下解除的 reset。

- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L231](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L231-L234)

### `rx_parser`（rx_parser）

每個 host 埠一份，解析從 host 收到的封包並分流。依 Ethernet / IP / UDP / RoCE 欄位把封包送往：控制平面（`rx_ls_parser`）、PTP（`ptp_top`）、sensor TX（`sensor_tx_pkt_proc`）、bridge（`bridge_pkt_proc`）；RoCE ACK 送往 `eth_pkt`。`stx_is_ready` 為 0 時不接收 sensor TX 資料。

- 輸入來自：`u_rx_ls_parser`（dev_ip_addr）；埠 `i_hif_axis_*`（i_hif_axis_*）；`u_tx_stream_buffer`（stx_is_ready）；本層邏輯「頂層 glue」（dev_mac_addr）
- 輸出送往：`u_eth_pkt`（tx_axis_*）；`u_bridge_pkt_proc`（brx_axis_*、＋dest_mac_addr、is_ptp_sync_msg）；`u_sensor_tx_pkt_proc`（stx_axis_*、＋dest_info）；`u_rx_ls_parser`（lsi_axis_*）；`u_ptp_top`（ptp_rx_axis_*）
- 參數：`AXI_DWIDTH = `HOST_WIDTH`、`AXI_LS_DWIDTH = 8`、`MTU = `HOST_MTU`、`USER_WIDTH = VLAN_TUSER`、`NUM_LS_INST = NUM_LS_RX_INST`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：for `gen_rx_parser`（i<HOST_IF_INST）
- 原始碼：[L383](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L383-L397)

### `u_rx_ls_parser`（rx_ls_parser）

控制平面（low-speed）封包處理。處理 ECB 暫存器讀寫（成為 APB master 1 存取全部暫存器）、ARP / ICMP ping、BOOTP、周邊事件通知，回應封包送往 `eth_pkt`；也輸出本機 IP 位址 `dev_ip_addr` 給 `rx_parser` 與 `dp_pkt_top`。

- 輸入來自：`u_eeprom_info`（eeprom_base_ip_addr、enum_data）；`i2c_ctrl_inst`（event_vec）；本模組的輸入埠（enum_data 等 3 條）；`rx_parser`（lsi_axis_*）；`u_eth_pkt`（pkt_inc）；`u_ptp_top`（hsb_stat 等 4 條）；`u_ptp_hif_cdc`（ptp_nano_sec_sync_hif、ptp_sec_sync_hif）；`spi_ctrl_inst`（event_vec）；`uart_ctrl_inst`（event_vec）；本層邏輯「頂層 glue」（dev_mac_addr）
- 輸出送往：`rx_parser`（dev_ip_addr）；`u_dp_pkt_top`（dev_ip_addr）；`u_eth_pkt`（tx_axis_*）；`u_apb_intc`（APB）
- 參數：`AXI_DWIDTH = `HOST_WIDTH`、`AXI_UWIDTH = VLAN_TUSER`、`AXI_LS_DWIDTH = 8`、`MTU = `HOST_MTU`、`NUM_HOST = `HOST_IF_INST`、`UUID = `UUID`、`SYNC_CLK = SYNC_CLK_HIF_APB`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L466](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L466-L477)

### `u_sys_init`（sys_init）

開機時的暫存器初始化。依 `init_reg` 表以 APB master 寫入 `N_INIT_REG` 筆暫存器，完成後 `sys_init_done` 拉高。

- 輸出送往：`u_apb_intc`（APB）；`u_eeprom_info`（sys_init_done）
- 參數：`N_REG = `N_INIT_REG`
- 所在區塊：`ifdef N_INIT_REG`
- 原始碼：[L539](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L539-L541)

### `u_init_done_sync`（data_sync）

把 APB 時脈下的 `init_done` 同步到 HIF 時脈（`init_done_hif_clk`）。它為 0 時 `o_hif_axis_tready` 為 0，`rx_parser` 的輸入 `tvalid` 也被遮掉，host 封包不被接收。

- 輸入來自：本層邏輯「頂層 glue」（init_done）
- 原始碼：[L583](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L583)

### `u_apb_intc`（apb_intc_top）

APB 互連。把各 APB master（ECB 的 `rx_ls_parser`、`sys_init`、`eeprom_info`）的存取，依位址分到各模組的暫存器：全域控制、周邊、PTP、每個 host 埠、每個 sensor RX / TX，以及頂層的使用者 APB 埠。

- 輸入來自：本模組的輸入埠（apb_prdata 等 3 條）；`u_rx_ls_parser`（APB）；`u_sys_init`（APB）；`u_eeprom_info`（APB）
- 輸出送往：本模組的輸出埠（o_apb_paddr 等 5 條）
- 參數：`N_EXT_APB = NUM_REG_INST`、`N_SENSOR_RX = NUM_SENSOR_RX`、`N_SENSOR_RX_MOD = num_sen_rx_mod`、`N_SENSOR_TX = NUM_SENSOR_TX`、`N_SENSOR_TX_MOD = num_sen_tx_mod`、`N_HOST = `HOST_IF_INST`、`N_HOST_MOD = num_host_mod`、`N_PER = 3`、`N_MPORT = 4`
- 原始碼：[L619](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L619-L629)

### `u_ptp_top`（ptp_top）

IEEE 1588 PTP 時鐘。從 `rx_parser` 收 PTP 封包、經 `eth_pkt` 送出 PTP 封包，維護秒與奈秒時間（`ptp_sec`、`ptp_nano_sec`）並輸出到頂層。只在未定義 `EXT_PTP` 時存在。

- 輸入來自：`rx_parser`（ptp_rx_axis_*）；`u_eth_pkt`（ptp_val）；本層邏輯「頂層 glue」（dev_mac_addr）
- 輸出送往：`u_rx_ls_parser`（hsb_stat 等 4 條）；本層邏輯「頂層 glue」（ptp_tx_axis_*、＋ptp_frac_nano_sec）；本模組的輸出埠（o_ptp_nanosec、o_ptp_sec）；`u_ptp_hif_cdc`（ptp_nano_sec、ptp_sec）；`u_ptp_apb_cdc`（ptp_nano_sec、ptp_sec）；`u_eth_pkt`（tx_axis_*）
- 參數：`HIF_CLK_FREQ = `HIF_CLK_FREQ`、`PTP_CLK_FREQ = `PTP_CLK_FREQ`、`AXI_DWIDTH = `HOST_WIDTH`、`NUM_HOST = `HOST_IF_INST`、`SYNC_CLK = SYNC_CLK_HIF_PTP`、`W_USER = VLAN_TUSER`
- 所在區塊：`ifndef EXT_PTP`
- 原始碼：[L690](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L690-L697)

### `u_glb_ctrl`（glb_ctrl_top）

全域控制、狀態暫存器與 GPIO。輸出全域控制字 `hsb_ctrl` 給頂層邏輯，狀態字含 UUID；GPIO 的輸出值與方向也由它的暫存器設定。

- 輸入來自：本模組的輸入埠（i_gpio）
- 輸出送往：本層邏輯「頂層 glue」（hsb_ctrl）；本模組的輸出埠（o_gpio、o_gpio_dir）
- 參數：`N_GPIO = `GPIO_INST`、`GPIO_RST_VAL = GPIO_RESET_VALUE`、`SYNC_CLK = SYNC_CLK_HIF_APB`
- 原始碼：[L776](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L776-L780)

### `u_eeprom_info`（eeprom_info）

開機時經 I2C 讀取板上 EEPROM，取得 MAC 位址、序號、base IP 等板級資訊，並檢查 CRC。讀取在 `sys_init_done` 之後進行，使用 APB master 2。只在定義 `ENUM_EEPROM` 時存在。

- 輸入來自：`u_sys_init`（sys_init_done）
- 輸出送往：`u_rx_ls_parser`（eeprom_base_ip_addr、enum_data）；本層邏輯「頂層 glue」（eeprom_crc_err 等 3 條）；`u_eeprom_ip_addr_vld_sync`（eeprom_ip_addr_vld）；`u_apb_intc`（APB）
- 參數：`CLK_FREQ = `APB_CLK_FREQ`、`REG_ADDR_BITS = `EEPROM_REG_ADDR_BITS`
- 所在區塊：`ifdef ENUM_EEPROM`
- 原始碼：[L822](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L822-L825)

### `u_eeprom_ip_addr_vld_sync`（data_sync）

把 EEPROM 讀出的 IP 位址有效旗標從 APB 時脈同步到 HIF 時脈，送給 `rx_ls_parser`。

- 輸入來自：`u_eeprom_info`（eeprom_ip_addr_vld）
- 原始碼：[L886](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L886)

### `u_eth_pkt`（eth_pkt）

每個 host 埠一份，把所有要送往 host 的封包來源以優先順序仲裁成一條輸出串流：感測器資料（`dp_pkt_top`）、PTP、RoCE ACK、控制平面回應、PAUSE、bridge。可選擇插入 VLAN tag，並輸出送出封包計數與 PTP 送出通知。

- 輸入來自：`rx_parser`（tx_axis_*）；`u_bridge_pkt_proc`（tx_axis_*）；`u_dp_pkt_top`（tx_axis_*）；`u_rx_ls_parser`（tx_axis_*）；`u_pause_gen`（tx_axis_*）；`u_ptp_top`（tx_axis_*）
- 輸出送往：`u_bridge_pkt_proc`（del_req_val）；埠 `o_hif_axis_*`（o_hif_axis_*）；`u_rx_ls_parser`（pkt_inc）；`u_ptp_top`（ptp_val）
- 參數：`N_INPT = PORT_NUM`、`W_DATA = `HOST_WIDTH`、`W_USER = VLAN_TUSER`、`SYNC_CLK = SYNC_CLK_HIF_APB`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：for `gen_eth_pkt`（i<HOST_IF_INST）
- 原始碼：[L966](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L966-L972)

### `u_ptp_hif_cdc`（streaming_cdc）

把 PTP 時間（秒 + 奈秒，80 位元）從 PTP 時脈連續搬到 HIF 時脈，給 `dp_pkt_top`（frame 時間戳）與 `rx_ls_parser` 使用。

- 輸入來自：本模組的輸入埠（ptp_nano_sec）；`u_ptp_top`（ptp_nano_sec、ptp_sec）
- 輸出送往：`u_rx_ls_parser`（ptp_nano_sec_sync_hif、ptp_sec_sync_hif）；`u_dp_pkt_top`（ptp_nano_sec_sync_hif、ptp_sec_sync_hif）；本層邏輯「頂層 glue」（ptp_sync_hif_valid）
- 參數：`DATA_WIDTH = 80`、`SRC_FREQ = `PTP_CLK_FREQ`、`DST_FREQ = `HIF_CLK_FREQ`
- 原始碼：[L1008](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1008-L1012)

### `u_ptp_apb_cdc`（streaming_cdc）

把 PTP 時間從 PTP 時脈連續搬到 APB 時脈，供頂層邏輯與 APB 時脈下的模組使用。

- 輸入來自：本模組的輸入埠（ptp_nano_sec）；`u_ptp_top`（ptp_nano_sec、ptp_sec）
- 輸出送往：本層邏輯「頂層 glue」（ptp_nano_sec_sync_apb 等 3 條）
- 參數：`DATA_WIDTH = 80`、`SRC_FREQ = `PTP_CLK_FREQ`、`DST_FREQ = `APB_CLK_FREQ`
- 原始碼：[L1022](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1022-L1026)

### `spi_ctrl_inst`（spi_ctrl_fsm）

SPI 主控制器。軟體經 APB 寫入命令與資料緩衝，由它產生 SPI 交易；完成時送事件給 `rx_ls_parser`。只在定義 `SPI_INST` 時存在。

- 輸入來自：本模組的輸入埠（spi_sdio_i）
- 輸出送往：本模組的輸出埠（o_spi_csn 等 4 條）；`u_rx_ls_parser`（event_vec）
- 所在區塊：`ifdef SPI_INST`
- 原始碼：[L1055](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1055-L1060)

### `i2c_ctrl_inst`（i2c_ctrl_fsm）

I2C 主控制器。軟體經 APB 寫入命令與資料緩衝，由它產生 I2C 交易；完成時送事件給 `rx_ls_parser`。只在定義 `I2C_INST` 時存在。

- 輸入來自：本模組的輸入埠（i2c_scl_i、i2c_sda_i）
- 輸出送往：本模組的輸出埠（o_i2c_scl_en、o_i2c_sda_en）；`u_rx_ls_parser`（event_vec）
- 所在區塊：`ifdef I2C_INST`
- 原始碼：[L1105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1105-L1110)

### `uart_ctrl_inst`（uart_ctrl_fsm）

UART 控制器，含收發 FIFO 與流量控制（CTS / RTS）；事件送給 `rx_ls_parser`。只在定義 `UART_INST` 時存在。

- 輸入來自：本模組的輸入埠（i_uart_cts、i_uart_rx）
- 輸出送往：本模組的輸出埠（o_uart_busy 等 3 條）；`u_rx_ls_parser`（event_vec）
- 參數：`NUM_INST = `UART_INST`
- 所在區塊：`ifdef UART_INST`
- 原始碼：[L1137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1137-L1145)

### `u_axis_sif_rx_buffer`（axis_buffer）

Bridge 模式下每個感測器介面一份的輸入緩衝：把感測器時脈、`SIF_RX_WIDTH` 寬的串流轉成 HIF 時脈、`HOST_WIDTH` 寬，存滿完整封包才送出（`WAIT2SEND = 1`）。

- 輸入來自：埠 `i_sif_axis_*`（i_sif_axis_*）
- 輸出送往：`u_routing_table`（sif_buf_axis_*）；`u_bridge_pkt_proc`（sif_buf_axis_*）
- 參數：`IN_DWIDTH = SIF_RX_WIDTH[m2]`、`OUT_DWIDTH = `HOST_WIDTH`、`WAIT2SEND = 1`、`BUF_DEPTH = HOST_BUF_DEPTH`、`W_USER = 2`、`DUAL_CLOCK = 1`
- 所在區塊：`ifdef BRIDGE_IF_INST`；for `gen_sif_buffer`（m2<BRIDGE_IF_INST）
- 原始碼：[L1184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1184-L1191)

### `u_routing_table`（routing_table）

Bridge 模式的 MAC 位址表。記錄每個 MAC 位址屬於哪個 host 埠或感測器介面，供 `bridge_pkt_proc` 查詢轉送目的地。

- 輸入來自：`u_bridge_pkt_proc`（rt_mac_addr、rt_mac_req）；`u_axis_sif_rx_buffer`（sif_buf_axis_*）
- 輸出送往：`u_bridge_pkt_proc`（chk_del_req 等 4 條）
- 參數：`N_INPT = `BRIDGE_IF_INST`、`N_HOST = `HOST_IF_INST`、`W_DATA = `HOST_WIDTH`、`DEPTH = 64`
- 所在區塊：`ifdef BRIDGE_IF_INST`
- 原始碼：[L1227](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1227-L1232)

### `u_bridge_pkt_proc`（bridge_pkt_proc）

Bridge 模式的封包轉送：把感測器介面收到的封包送往 host 埠、把 host 收到的封包送往感測器介面，目的地由 `routing_table` 查表決定。

- 輸入來自：`rx_parser`（brx_axis_*、＋dest_mac_addr、is_ptp_sync_msg）；`u_routing_table`（chk_del_req 等 4 條）；`u_eth_pkt`（del_req_val）；`u_axis_sif_rx_buffer`（sif_buf_axis_*）
- 輸出送往：`u_eth_pkt`（tx_axis_*）；埠 `o_sif_axis_*`（o_sif_axis_*）；`u_routing_table`（rt_mac_addr、rt_mac_req）
- 參數：`AXI_DWIDTH = `HOST_WIDTH`、`NUM_HOST = `HOST_IF_INST`、`NUM_SENSOR = `BRIDGE_IF_INST`、`FREQ = `HIF_CLK_FREQ`、`SIF_DWIDTH = `DATAPATH_WIDTH`、`W_SIF_TX = SIF_TX_WIDTH`、`HOST_MTU = `HOST_MTU`、`SYNC_CLK = SYNC_CLK_HIF_APB`
- 所在區塊：`ifdef BRIDGE_IF_INST`
- 原始碼：[L1261](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1261-L1270)

### `u_sen_rx_data_gen`（data_gen）

每個 sensor RX 一份的測試資料產生器（PRBS 等）。暫存器選擇時，`packetizer_top` 的輸入由感測器改接到它。只在定義 `SIF_RX_DATA_GEN` 時存在。

- 輸出送往：`packetizer_top_inst`（sen_rx_mux_axis_*）
- 參數：`W_DATA = SIF_RX_WIDTH[i]`
- 所在區塊：`ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST`；`ifdef SIF_RX_DATA_GEN`；for `gen_data_gen_inst`（i<SENSOR_RX_IF_INST）
- 原始碼：[L1380](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1380-L1382)

### `packetizer_top_inst`（packetizer_top）

每個 sensor RX 一份。把感測器串流在位元層級重新排列、分到一或多個 Virtual Port，並從感測器時脈跨到 HIF 時脈；同時輸出 frame 開始脈衝 `sif_sof`。

- 輸入來自：埠 `i_sif_axis_*`（sen_rx_mux_axis_*）；`u_sen_rx_data_gen`（sen_rx_mux_axis_*）
- 輸出送往：`u_dp_pkt_top`（pkt_rx_axis_*、＋sif_sof）
- 參數：`DIN_WIDTH = SIF_RX_WIDTH[i]`、`DOUT_WIDTH = `HOST_WIDTH`、`W_USER = `DATAUSER_WIDTH`、`SORT_RESOLUTION = PACK_SORT_RESOLUTION`、`VP_COUNT = PACK_VP_COUNT`、`VP_SIZE = PACK_VP_SIZE`、`MIXED_VP_SIZE = PACK_MIXED_VP_SIZE`、`DYNAMIC_VP = PACK_DYN_VP`、`NUM_CYCLES = PACK_NUM_CYCLES`、`PACKETIZER_ENABLE = SIF_RX_PACKETIZER_EN[i]`、`PATTERN_MASK = PACK_PATTERN_MASK`、`MTU = `HOST_MTU`
- 所在區塊：`ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST`；for `gen_pack_inst`（i<SENSOR_RX_IF_INST）
- 原始碼：[L1482](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1482-L1495)

### `u_dp_pkt_top`（dp_pkt_top）

感測器資料的封包化。把所有 Virtual Port 的資料切成 RoCEv2（或 1722B CoE）封包，加上 Ethernet / IP / UDP / BTH 等 header 與 ICRC，依 config RAM 決定目的 host 與 buffer；frame 結束時另送 metadata 封包。

- 輸入來自：`u_rx_ls_parser`（dev_ip_addr）；`packetizer_top_inst`（pkt_rx_axis_*、＋sif_sof）；`u_ptp_hif_cdc`（ptp_nano_sec_sync_hif、ptp_sec_sync_hif）；本層邏輯「頂層 glue」（dev_mac_addr）
- 輸出送往：`u_eth_pkt`（tx_axis_*）
- 參數：`N_INPT = TOTAL_VP_WIDTH`、`W_DATA = `HOST_WIDTH`、`W_USER = VLAN_TUSER`、`N_HOST = `HOST_IF_INST`、`MTU = `HOST_MTU`、`BUFFER_4K_REG = 1`、`DIS_COE = `REMOVE_COE`、`SYNC_CLK = SYNC_CLK_HIF_APB`
- 所在區塊：`ifndef BRIDGE_IF_INST`；`ifdef SENSOR_RX_IF_INST`
- 原始碼：[L1555](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1555-L1564)

### `u_sensor_tx_pkt_proc`（sensor_tx_pkt_proc）

host 往 sensor TX 的資料前處理：去掉封包 header 與 ICRC，依目的 QP 分到對應的 sensor TX 通道。

- 輸入來自：`rx_parser`（stx_axis_*、＋dest_info）
- 輸出送往：`u_tx_stream_buffer`（sbuf_axis_*）
- 參數：`AXI_DWIDTH = `HOST_WIDTH`、`NUM_HOST = `HOST_IF_INST`、`NUM_SENSOR = `SENSOR_TX_IF_INST`
- 所在區塊：`ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST`
- 原始碼：[L1659](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1659-L1663)

### `u_tx_stream_buffer`（tx_stream_buffer）

每個 sensor TX 一份的輸出緩衝：從 HIF 時脈跨到感測器時脈，預填到 almost-full 後開始送出；依水位產生 PAUSE 請求與 `stx_is_ready`。

- 輸入來自：`u_sensor_tx_pkt_proc`（sbuf_axis_*）
- 輸出送往：`rx_parser`（stx_is_ready）；埠 `o_sif_axis_*`（o_sif_axis_*）；`u_pause_gen`（tx_pause_quanta）；本層邏輯「頂層 glue」（tx_pause_req）
- 參數：`HOST_DWIDTH = `HOST_WIDTH`、`NUM_HOSTS = `HOST_IF_INST`、`SENSOR_DWIDTH = SIF_TX_WIDTH[i]`、`FIFO_DEPTH = SIF_TX_BUF_SIZE [i]`、`MTU = `HOST_MTU`
- 所在區塊：`ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST`；for `gen_stx_buf`（i<SENSOR_TX_IF_INST）
- 原始碼：[L1688](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1688-L1695)

### `u_pause_gen`（pause_gen）

每個 host 埠一份，在 `tx_stream_buffer` 要求時產生乙太網路 PAUSE 封包，送往 `eth_pkt`。

- 輸入來自：`u_tx_stream_buffer`（tx_pause_quanta）；本層邏輯「頂層 glue」（dev_mac_addr、host_pause_req）
- 輸出送往：`u_eth_pkt`（tx_axis_*）
- 參數：`AXI_DWIDTH = `HOST_WIDTH`
- 所在區塊：`ifndef BRIDGE_IF_INST`；`ifdef SENSOR_TX_IF_INST`；for `gen_pause`（i<HOST_IF_INST）
- 原始碼：[L1740](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1740-L1742)

### 本層邏輯「頂層 glue」

頂層自己的 always / assign：`init_done` 閘控（初始化完成前擋住部分輸出）、裝置 MAC / IP 位址的組合，以及把各 SIF TX 的 pause 請求合併成每個 host 埠一個。

- 輸入來自：`u_eeprom_info`（eeprom_crc_err 等 3 條）；`u_glb_ctrl`（hsb_ctrl）；本模組的輸入埠（i_enum_vld、i_mac_addr）；`u_ptp_top`（ptp_tx_axis_*、＋ptp_frac_nano_sec）；`u_ptp_apb_cdc`（ptp_nano_sec_sync_apb 等 3 條）；`u_ptp_hif_cdc`（ptp_sync_hif_valid）；`u_tx_stream_buffer`（tx_pause_req）
- 輸出送往：`rx_parser`（dev_mac_addr）；`u_rx_ls_parser`（dev_mac_addr）；`u_ptp_top`（dev_mac_addr）；`u_dp_pkt_top`（dev_mac_addr）；`u_pause_gen`（dev_mac_addr、host_pause_req）；本模組的輸出埠（i_ptp_sec、o_init_done）；`u_init_done_sync`（init_done）
- 詳細說明：[頂層 glue](HOLOLINK_top-logic.md)

## 運作細節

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

## 參考

<details markdown="1"><summary>參數（1）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `BUILD_REV` | `48'h0` |  |

</details>

<details markdown="1"><summary>連線明細（73）</summary>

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

Assertion instance（不畫）：`assert_sif_input_axis`（axis_checker）、`assert_sif_output_axis`（axis_checker）、`assert_hif_input_axis`（axis_checker）、`assert_hif_output_axis`（axis_checker）。

<details markdown="1"><summary>埠（71）</summary>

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
