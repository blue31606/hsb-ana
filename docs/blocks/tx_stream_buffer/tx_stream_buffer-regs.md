# `tx_stream_buffer`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › **暫存器**

[![暫存器](tx_stream_buffer-regs.svg)](tx_stream_buffer-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_sensor_tx_data_regs`（s_apb_reg）

[原始碼 L121](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L121)。參數：`N_CTRL = N_CTRL_REG`（= 5）、`N_STAT = N_STAT_REG`（= 3）。

偏移是相對於這個區塊的 APB 基底。控制字從 0x00 起，每字 4 byte；狀態字從 `R_CTRL × 4`（= 0x80） 起。下表列出 RTL 裡實際用到的每一個字，以及用到它的那一行。

| 偏移 | 類型 | 字 | 用途（RTL） |
|---|---|---|---|
| `0x00` | 控制（RW） | `ctrl_reg[0]` | [L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L184) `assign tx_data_output_ena = ctrl_reg[0][0];`<br/>[L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L185) `assign pause_ena = ctrl_reg[0][1];`<br/>[L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L186) `assign prog_thresh_ena = ctrl_reg[0][2];` |
| `0x04` | 控制（RW） | `ctrl_reg[1]` | [L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L189) `assign sw_almost_full_thresh = ctrl_reg[1];` |
| `0x08` | 控制（RW） | `ctrl_reg[2]` | [L190](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L190) `assign sw_almost_empty_thresh = ctrl_reg[2];` |
| `0x0C` | 控制（RW） | `ctrl_reg[3]` | [L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L191) `assign host_pause_mapping = ctrl_reg[3];` |
| `0x10` | 控制（RW） | `ctrl_reg[4]` | [L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L192) `assign o_pause_quanta = is_quanta_overwrite ? ctrl_reg[4][15:0] : 16'hFFFF;`<br/>[L342](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L342) `quanta_reg #lt;= ctrl_reg[4][15:0];`<br/>[L346](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L346) `if (ctrl_reg[4][15:0] != quanta_reg) begin` |
| `0x80` | 狀態（RO） | `stat_reg[0]` | [L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L194) `assign stat_reg[0] = high_watermark;` |
| `0x84` | 狀態（RO） | `stat_reg[1]` | [L195](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L195) `assign stat_reg[1] = low_watermark;` |
| `0x88` | 狀態（RO） | `stat_reg[2]` | [L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L196) `assign stat_reg[2] = {saw_overflow, saw_underflow};` |

`N_CTRL` = 5（RTL 用到 5 個）、`N_STAT` = 3（RTL 用到 3 個）。沒有列出的字仍可讀寫，但沒有接到任何邏輯。

## 暫存器總表裡的這個區塊

取自[暫存器總表](../system/registers.md)。多實例的區塊列實例 0 的位址。

| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |
|---|---|---|---|---:|
| `0x0120_0000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | `tx_stream_buffer` | 0x1_0000 / SENSOR_TX_IF_INST | 8 |

| 位址 | 名稱 | 類型 | Reset | 區塊 | 說明 |
|---|---|---|---|---|---|
| `0x0120_0000` | `ctrl` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | [0] 輸出啟用、[1] pause、[2] 程式化門檻、[4] 統計 reset、[8] 除錯清空 |
| `0x0120_0004` | `sw_almost_full_thresh` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) |  |
| `0x0120_0008` | `sw_almost_empty_thresh` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) |  |
| `0x0120_000C` | `host_pause_mapping` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | 哪些 host 埠送 PAUSE |
| `0x0120_0010` | `pause_quanta` | RW | `0x00000000` | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | [15:0] |
| `0x0120_0080` | `high_watermark` | RO |  | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) |  |
| `0x0120_0084` | `low_watermark` | RO |  | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) |  |
| `0x0120_0088` | `status` | RO |  | [SIF TX（tx_stream_buffer）](../tx_stream_buffer/README.md#暫存器) | [1] overflow、[0] underflow |
