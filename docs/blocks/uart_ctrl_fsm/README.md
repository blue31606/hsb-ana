# `uart_ctrl_fsm`

位置：[`HOLOLINK_top`](../README.md) › **`uart_ctrl_fsm`**（`uart_ctrl_inst`）

原始碼：[`fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv)（629 行）。分類：周邊介面。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![uart_ctrl_fsm block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](uart_ctrl_fsm-logic.md) | UART 的暫存器介面與 FIFO 管理。 |
| [暫存器](uart_ctrl_fsm-regs.md) | `u_reg_map` 的位址與用途；總表 10 個暫存器 |

## 說明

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
| 鮑率 | 每 `baud_div + 1` 個 APB 時脈產生一次 `baud_tick`，每個位元 8 次取樣（`OVERSAMPLE = 8`）：`baud = f_APB / (8 × (baud_div + 1))`。埠的註解寫「16x oversampling」，與參數不符 | [uart.sv#L17](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L17)、[uart.sv#L64–L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L64-L80)（[NT-9](../system/issues.md)） |
| FIFO | TX、RX 各 256 byte；門檻 0 時預設 almost full 252、almost empty 4 | [uart_ctrl_fsm.sv#L21](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L21)、[uart_ctrl_fsm.sv#L157–L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L157-L160) |
| 流控 | `0x00[14]` 啟用時，CTS 為高就停止送出；RTS = RX FIFO almost full（或 RX 未啟用）；RTS 為高時接收端也不接受新的 start bit（[uart_ctrl_fsm.sv#L518](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L518)） | [uart_ctrl_fsm.sv#L400–L404](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L400-L404) |
| 雜訊濾波 | `0x10`：`[3:0]` 視窗、`[7:4]` start bit 多數決門檻、`[11:8]` 資料位元多數決門檻、`[16]` 啟用；多數決失敗設 glitch error | [uart_ctrl_fsm.sv#L213–L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L213-L216) |
| 資料暫存器 | `0x140` TX（讀：FIFO 滿時 `0xFF`）、`0x144` RX、`0x148` 最後收到的 byte | [uart_ctrl_fsm.sv#L581–L600](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L581-L600) |
| 狀態 `0x80` | `[0]` TX busy、`[1]` RX busy、`[2]` TX 滿、`[3]` TX 空、`[4]` RX 滿、`[5]` RX 非空、`[6]` parity error、`[7]` frame error、`[8]` / `[9]` TX / RX overflow、`[10]` last RX 有效、`[11]` CTS、`[12]` RTS、`[13]` glitch error | [uart_ctrl_fsm.sv#L220–L233](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L220-L233) |
| 中斷 `0x08` / `0x84` | `[0]` TX 空、`[1]` TX almost full、`[2]` TX almost empty、`[3]` RX 非空、`[4]` glitch error | [uart_ctrl_fsm.sv#L200–L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L200-L204)、[uart_ctrl_fsm.sv#L236–L240](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L236-L240) |

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `NUM_INST` | `1` |  |
| `FIFO_DEPTH` | `256` |  |
| `UART_ADDR_WIDTH` | `9` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`uart_ctrl_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1145) | `NUM_INST = `UART_INST` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) |  | [L65](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L65-L70) |
| `tx_fifo` | [`sc_fifo`](../lib/sc_fifo.md) |  | [L257](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L257-L263) |
| `rx_fifo` | [`sc_fifo`](../lib/sc_fifo.md) |  | [L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L312-L318) |
| `uart_core` | [`uart`](uart.md) |  | [L364](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L364-L367) |
| `uart_int_pulse_gen` | [`edge_to_pulse`](../lib/edge_to_pulse.md) |  | [L496](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L496-L500) |

<details><summary>連線明細</summary>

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

## 埠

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

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`uart_ctrl_inst`
