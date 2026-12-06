# `uart_ctrl_fsm`

位置：[`HOLOLINK_top`](../README.md) › **`uart_ctrl_fsm`**（`uart_ctrl_inst`）

## 功能綜觀

UART 控制器（定義 `UART_INST` 時存在）。APB 暫存器設定鮑率與格式，送出 / 接收資料經 FIFO 緩衝，`uart` 核心負責位元層收發；錯誤與 FIFO 狀態可產生中斷。

原始碼：[`fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv)（629 行）。分類：周邊介面。

## 方塊圖

[![uart_ctrl_fsm block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | UART 的 APB 暫存器：鮑率除數、資料位元數、同位、停止位元、流量控制、中斷致能等設定，以及 FIFO 與錯誤狀態。 |
| `tx_fifo` | [`sc_fifo`](../lib/sc_fifo.md) | 送出 FIFO：APB 寫入的資料依序存入，`uart_core` 每送完一個字元讀出下一個。 |
| `rx_fifo` | [`sc_fifo`](../lib/sc_fifo.md) | 接收 FIFO：`uart_core` 收到的字元寫入，APB 讀取時讀出。 |
| `uart_core` | [`uart`](uart.md) | UART 位元層：依鮑率除數產生取樣時序，送出 / 接收起始位元、資料、同位與停止位元，並偵測 frame / 同位錯誤與雜訊。 |
| `uart_int_pulse_gen` | [`edge_to_pulse`](../lib/edge_to_pulse.md) | 把各中斷狀態（接收非空、錯誤等）的上升沿轉成脈衝，合成 `uart_interrupt` 輸出。 |
| 本層邏輯「本層邏輯」 | — | UART 的暫存器介面與 FIFO 管理。 |

### `u_reg_map`（s_apb_reg）

UART 的 APB 暫存器：鮑率除數、資料位元數、同位、停止位元、流量控制、中斷致能等設定，以及 FIFO 與錯誤狀態。

- 輸入來自：埠 `APB`（APB）；`rx_fifo`（stat_reg）；`tx_fifo`（stat_reg）；本模組的輸入埠（stat_reg）；`uart_core`（stat_reg）
- 輸出送往：`uart_core`（baud_div 等 13 條）；`uart_int_pulse_gen`（rx_glitch_error_int_status 等 5 條）；`tx_fifo`（tx_fifo_rd）；本模組的輸出埠（uart_rts）
- 參數：`N_CTRL = 5`、`N_STAT = 2`、`W_OFST = 8`、`SAME_CLK = 1`
- 原始碼：[L65](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L65-L70)

### `tx_fifo`（sc_fifo）

送出 FIFO：APB 寫入的資料依序存入，`uart_core` 每送完一個字元讀出下一個。

- 輸入來自：`u_reg_map`（tx_fifo_rd）；埠 `APB`（APB）；本模組的輸入埠（tx_fifo_rd）；`uart_core`（tx_fifo_rd）
- 輸出送往：本層邏輯「本層邏輯」（tx_fifo_aempty_hw、tx_fifo_afull_hw）；`uart_core`（uart_tx_data、uart_tx_valid）；`u_reg_map`（stat_reg）；本模組的輸出埠（uart_busy）
- 參數：`DATA_WIDTH = 8`、`ALMOST_FULL = FIFO_DEPTH-1`、`ALMOST_EMPTY = 1`、`MEM_STYLE = "BLOCK"`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L257](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L257-L263)

### `rx_fifo`（sc_fifo）

接收 FIFO：`uart_core` 收到的字元寫入，APB 讀取時讀出。

- 輸入來自：`uart_core`（rx_fifo_din、rx_fifo_wr_safe）；本層邏輯「本層邏輯」（rx_fifo_rd）
- 輸出送往：本層邏輯「本層邏輯」（rx_fifo_aempty_hw 等 4 條）；`uart_int_pulse_gen`（rx_not_empty_int_status）；`u_reg_map`（stat_reg）；本模組的輸出埠（uart_busy）；`uart_core`（uart_rx_ready）
- 參數：`DATA_WIDTH = 8`、`ALMOST_FULL = FIFO_DEPTH-1`、`ALMOST_EMPTY = 1`、`MEM_STYLE = "BLOCK"`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L312-L318)

### `uart_core`（uart）

UART 位元層：依鮑率除數產生取樣時序，送出 / 接收起始位元、資料、同位與停止位元，並偵測 frame / 同位錯誤與雜訊。

- 輸入來自：`u_reg_map`（baud_div 等 13 條）；`rx_fifo`（uart_rx_ready）；`tx_fifo`（uart_tx_data、uart_tx_valid）；本模組的輸入埠（rx_enable 等 6 條）；本層邏輯「本層邏輯」（data_width_actual）
- 輸出送往：本層邏輯「本層邏輯」（rx_frame_error 等 3 條）；`rx_fifo`（rx_fifo_din、rx_fifo_wr_safe）；`u_reg_map`（stat_reg）；本模組的輸出埠（uart_busy、uart_tx）；`tx_fifo`（tx_fifo_rd）
- 參數：`OVERSAMPLE = 8`、`DATA_WIDTH = 8`
- 原始碼：[L364](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L364-L367)

### `uart_int_pulse_gen`（edge_to_pulse）

把各中斷狀態（接收非空、錯誤等）的上升沿轉成脈衝，合成 `uart_interrupt` 輸出。

- 輸入來自：`u_reg_map`（rx_glitch_error_int_status 等 5 條）；`rx_fifo`（rx_not_empty_int_status）
- 輸出送往：本模組的輸出埠（uart_interrupt）
- 參數：`WIDTH = 5`、`PULSE_WIDTH = 1`、`EDGE_TYPE = "RISING"`
- 原始碼：[L496](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L496-L500)

### 本層邏輯「本層邏輯」

UART 的暫存器介面與 FIFO 管理。資料寬度設定 `data_width_sel`（00 / 01 / 10 / 11）轉成實際位元數 8 / 7 / 6 / 5 給核心。資料暫存器（APB 位址 0x40 / 0x44 / 0x48）：寫 0x40 把一個 byte 推進 TX FIFO（讀它可知 TX FIFO 是否滿）；讀 0x44 從 RX FIFO 取出一個 byte（FIFO 空時不取）；讀 0x48 得到最後一次讀出的 RX byte（`last_rx_byte`，不會從 FIFO 取）；其他位址讀到 `0xDEADBEEF`。APB 回應延遲兩拍（`data_pready_reg`）。狀態旗標都是 sticky：TX FIFO 空 / 幾乎滿 / 幾乎空、RX 同位元錯、frame 錯、glitch 錯、TX / RX 溢位，一旦發生就保持，直到軟體寫對應的清除位元（FIFO reset 也會清除 FIFO 相關的旗標）。`rx_fifo_level` 自己追蹤 RX FIFO 筆數（寫加一、讀減一）。

- 輸入來自：`rx_fifo`（rx_fifo_aempty_hw 等 4 條）；`uart_core`（rx_frame_error 等 3 條）；`tx_fifo`（tx_fifo_aempty_hw、tx_fifo_afull_hw）
- 輸出送往：`uart_core`（data_width_actual）；`rx_fifo`（rx_fifo_rd）
- 詳細說明：[本層邏輯](uart_ctrl_fsm-logic.md)

## 運作細節

### UART

| Offset | 說明 |
|---|---|
| 0x00 | `[0]` 啟用、`[1]` TX、`[2]` RX、`[3]` loopback、`[5:4]` 資料位元（8/7/6/5）、`[7:6]` parity（無 / 奇 / 偶）、`[8]` / `[9]` TX / RX FIFO reset、`[13:12]` stop bit（1 / 1.5 / 2）、`[14]` 硬體流控、`[23:16]` / `[31:24]` RX FIFO almost full / empty 門檻 |
| 0x04 | `[15:0]` 鮑率除數、`[23:16]` / `[31:24]` TX FIFO 門檻 |
| 0x08 | 中斷啟用 |
| 0x0C | 中斷清除 |
| 0x10 | `[3:0]` 雜訊濾波視窗、`[7:4]` / `[11:8]` start / data bit 多數決門檻、`[16]` 濾波啟用 |
| 0x80 / 0x84 | 狀態 / 中斷狀態 |
| 0x140 | TX 資料（讀回：TX FIFO 滿時 0xFF） |
| 0x144 | RX 資料（讀取時彈出 RX FIFO） |
| 0x148 | 最後收到的 byte（`ctrl[10]` 清除） |

FIFO 深度 256（模擬 64）。`uart_irq` 進事件向量 bit 4。暫存器說明取自 RTL 與 `hololink.cpp` 第 85 行起的註解。

#### UART 細節

| 項目 | 值 | 原始碼 |
|---|---|---|
| 鮑率 | 每 `baud_div + 1` 個 APB 時脈產生一次 `baud_tick`，每個位元 8 次取樣（`OVERSAMPLE = 8`）：`baud = f_APB / (8 × (baud_div + 1))` | [uart.sv#L17](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L17)、[uart.sv#L64–L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L64-L80) |
| FIFO | TX、RX 各 256 byte；門檻 0 時預設 almost full 252、almost empty 4 | [uart_ctrl_fsm.sv#L21](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L21)、[uart_ctrl_fsm.sv#L157–L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L157-L160) |
| 流控 | `0x00[14]` 啟用時，CTS 為高就停止送出；RTS = RX FIFO almost full（或 RX 未啟用）；RTS 為高時接收端也不接受新的 start bit（[uart_ctrl_fsm.sv#L518](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L518)） | [uart_ctrl_fsm.sv#L400–L404](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L400-L404) |
| 雜訊濾波 | `0x10`：`[3:0]` 視窗、`[7:4]` start bit 多數決門檻、`[11:8]` 資料位元多數決門檻、`[16]` 啟用；多數決失敗設 glitch error | [uart_ctrl_fsm.sv#L213–L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L213-L216) |
| 資料暫存器 | `0x140` TX（讀：FIFO 滿時 `0xFF`）、`0x144` RX、`0x148` 最後收到的 byte | [uart_ctrl_fsm.sv#L581–L600](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L581-L600) |
| 狀態 `0x80` | `[0]` TX busy、`[1]` RX busy、`[2]` TX 滿、`[3]` TX 空、`[4]` RX 滿、`[5]` RX 非空、`[6]` parity error、`[7]` frame error、`[8]` / `[9]` TX / RX overflow、`[10]` last RX 有效、`[11]` CTS、`[12]` RTS、`[13]` glitch error | [uart_ctrl_fsm.sv#L220–L233](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L220-L233) |
| 中斷 `0x08` / `0x84` | `[0]` TX 空、`[1]` TX almost full、`[2]` TX almost empty、`[3]` RX 非空、`[4]` glitch error | [uart_ctrl_fsm.sv#L200–L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L200-L204)、[uart_ctrl_fsm.sv#L236–L240](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L236-L240) |

## 暫存器

[暫存器位址與欄位](uart_ctrl_fsm-regs.md)：`u_reg_map`，共 10 個暫存器。

## 參考

<details markdown="1"><summary>參數（3）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `NUM_INST` | `1` |  |
| `FIFO_DEPTH` | `256` |  |
| `UART_ADDR_WIDTH` | `9` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`uart_ctrl_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1145) | `NUM_INST = `UART_INST` |

</details>

<details markdown="1"><summary>連線明細（27）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_map` | `uart_core` | baud_div 等 13 條 | `baud_div`、`glitch_data_bit_majority`、`glitch_filter_en`、`glitch_start_bit_majority`、`glitch_window_width`、`loopback_en`、`parity_mode`、`rx_enable` …（共 13） |
| `u_reg_map` | `uart_int_pulse_gen` | rx_glitch_error_int_status 等 5 條 | `rx_glitch_error_int_status`、`rx_not_empty_int_status`、`tx_aempty_int_status`、`tx_afull_int_status`、`tx_empty_int_status` |
| `u_reg_map` | `tx_fifo` | tx_fifo_rd | `tx_fifo_rd` |
| `u_reg_map` | `其他（輸出）` | uart_rts | `uart_rts` |
| `APB（輸入）` | `u_reg_map` | APB | `ctrl_apb_m2s` |
| `APB（輸入）` | `tx_fifo` | APB | `tx_fifo_din` |
| `rx_fifo` | `本層邏輯` | rx_fifo_aempty_hw 等 4 條 | `rx_fifo_aempty_hw`、`rx_fifo_afull_hw`、`rx_fifo_dout`、`rx_fifo_dval` |
| `rx_fifo` | `uart_int_pulse_gen` | rx_not_empty_int_status | `rx_not_empty_int_status` |
| `rx_fifo` | `u_reg_map` | stat_reg | `stat_reg` |
| `rx_fifo` | `其他（輸出）` | uart_busy | `uart_busy` |
| `rx_fifo` | `uart_core` | uart_rx_ready | `uart_rx_ready` |
| `uart_core` | `本層邏輯` | rx_frame_error 等 3 條 | `rx_frame_error`、`rx_glitch_error`、`rx_parity_error` |
| `tx_fifo` | `本層邏輯` | tx_fifo_aempty_hw、tx_fifo_afull_hw | `tx_fifo_aempty_hw`、`tx_fifo_afull_hw` |
| `tx_fifo` | `uart_core` | uart_tx_data、uart_tx_valid | `uart_tx_data`、`uart_tx_valid` |
| `tx_fifo` | `u_reg_map` | stat_reg | `stat_reg` |
| `tx_fifo` | `其他（輸出）` | uart_busy | `uart_busy` |
| `其他（輸入）` | `u_reg_map` | stat_reg | `stat_reg` |
| `其他（輸入）` | `tx_fifo` | tx_fifo_rd | `tx_fifo_rd` |
| `其他（輸入）` | `uart_core` | rx_enable 等 6 條 | `rx_enable`、`tx_enable`、`uart_enable`、`uart_rts`、`uart_rx`、`uart_tx_valid` |
| `其他（輸入）` | `其他（輸出）` | uart_rts | `uart_rts` |
| `uart_int_pulse_gen` | `其他（輸出）` | uart_interrupt | `uart_interrupt` |
| `uart_core` | `rx_fifo` | rx_fifo_din、rx_fifo_wr_safe | `rx_fifo_din`、`rx_fifo_wr_safe` |
| `uart_core` | `u_reg_map` | stat_reg | `stat_reg` |
| `uart_core` | `其他（輸出）` | uart_busy、uart_tx | `uart_busy`、`uart_tx` |
| `uart_core` | `tx_fifo` | tx_fifo_rd | `tx_fifo_rd` |
| `本層邏輯` | `uart_core` | data_width_actual | `data_width_actual` |
| `本層邏輯` | `rx_fifo` | rx_fifo_rd | `rx_fifo_rd` |

</details>

<details markdown="1"><summary>埠（11）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `uart_tx` | 輸出 | 1 |
| `uart_rx` | 輸入 | 1 |
| `uart_rts` | 輸出 | 1 |
| `uart_cts` | 輸入 | 1 |
| `uart_enable_override` | 輸入 | 1 |
| `uart_busy` | 輸出 | 1 |
| `uart_interrupt` | 輸出 | 1 |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`uart_ctrl_inst`）
