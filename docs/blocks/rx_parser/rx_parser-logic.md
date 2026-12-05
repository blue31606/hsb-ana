# `rx_parser`：暫存器・統計

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › **暫存器・統計**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：

本模組的暫存器讀寫與統計計數器（各類封包數、錯誤數等）。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `u_reg_map` | `stat_reg` |

## 原始碼

送出的訊號在這些行被指定：[`stat_reg` L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L191)、[`stat_reg` L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L192)。
