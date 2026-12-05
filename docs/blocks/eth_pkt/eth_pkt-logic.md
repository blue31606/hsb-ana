# `eth_pkt`：DP 間隔・MAC 逾時・統計

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](README.md) › **DP 間隔・MAC 逾時・統計**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：

Data Plane 封包間隔控制、MAC 逾時偵測與統計計數。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_reg_map` | `ctrl_reg` |
| → | `其他（輸出埠）` | `o_pkt_inc`、`o_ptp_val` |
| → | `u_reg_map` | `stat_reg` |

## 原始碼

送出的訊號在這些行被指定：[`stat_reg` L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L57)、[`o_ptp_val` L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L150)、[`o_pkt_inc` L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L204)、[`o_pkt_inc` L207](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L207)。
