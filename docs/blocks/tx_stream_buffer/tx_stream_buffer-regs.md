# `tx_stream_buffer`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › **暫存器**

## 概要

`tx_stream_buffer` 的 APB 暫存器：`u_sensor_tx_data_regs`（s_apb_reg）。基底：`0x01200000`（SIF TX（tx_stream_buffer））。每個 instance 一節：先列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與接到的訊號），RAM 則列內容配置與使用端接線。
## 圖

[![暫存器](tx_stream_buffer-regs.svg)](tx_stream_buffer-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。


## `u_sensor_tx_data_regs`（s_apb_reg）

[原始碼 L121](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L121)。參數：`N_CTRL = N_CTRL_REG`（= 5）、`N_STAT = N_STAT_REG`（= 3）。

**位址對照表**：基底 `0x01200000`（SIF TX（tx_stream_buffer））。控制字從偏移 0x00 起，狀態字從 0x80 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。

| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |
|---|---|---|---|---|---|---|---|
| `0x01200000` | `0x00` | `ctrl` | RW | `0x00000000` | [0] | `ctrl_reg[0]` → [`tx_data_output_ena`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L184) | [0] 輸出啟用、[1] pause、[2] 程式化門檻、[4] 統計 reset、[8] 除錯清空 |
|  |  |  |  |  | [1] | `ctrl_reg[0]` → [`pause_ena`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L185) |  |
|  |  |  |  |  | [2] | `ctrl_reg[0]` → [`prog_thresh_ena`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L186) |  |
| `0x01200004` | `0x04` | `sw_almost_full_thresh` | RW | `0x00000000` | [31:0] | `ctrl_reg[1]` → [`sw_almost_full_thresh`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L189) |  |
| `0x01200008` | `0x08` | `sw_almost_empty_thresh` | RW | `0x00000000` | [31:0] | `ctrl_reg[2]` → [`sw_almost_empty_thresh`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L190) |  |
| `0x0120000C` | `0x0C` | `host_pause_mapping` | RW | `0x00000000` | [31:0] | `ctrl_reg[3]` → [`host_pause_mapping`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L191) | 哪些 host 埠送 PAUSE |
| `0x01200010` | `0x10` | `pause_quanta` | RW | `0x00000000` | [15:0] | `ctrl_reg[4]` → [`o_pause_quanta`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L192) | [15:0] |
|  |  |  |  |  | [15:0] | `ctrl_reg[4]` → [`quanta_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L342) |  |
|  |  |  |  |  | [15:0] | `ctrl_reg[4]` ← [`quanta_reg) begin`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L346) |  |
| `0x01200080` | `0x80` | `high_watermark` | RO |  | [31:0] | `stat_reg[0]` ← [`high_watermark`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L194) |  |
| `0x01200084` | `0x84` | `low_watermark` | RO |  | [31:0] | `stat_reg[1]` ← [`low_watermark`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L195) |  |
| `0x01200088` | `0x88` | `status` | RO |  | [31:0] | `stat_reg[2]` ← [`{saw_overflow, saw_underflow}`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L196) | [1] overflow、[0] underflow |

`N_CTRL` = 5（RTL 用到 5 個）、`N_STAT` = 3（RTL 用到 3 個）。表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。

## 相關

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0120_0000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | `tx_stream_buffer` | 0x1_0000 / SENSOR_TX_IF_INST | 8 |
