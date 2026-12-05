# `rx_parser`：讀出控制・分流

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › **讀出控制・分流**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：hdr_ready → hdr_rden

讀出控制：metadata FIFO 有資料（`hdr_ready`）時讀一筆（`hdr_rden`），依分類把資料 FIFO 的封包送往對應的出口（`rx_ls_parser`、PTP、`sensor_tx_pkt_proc`、bridge、`eth_pkt`）。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_roce_ack` | `ack_empty` |
| ← | `fcs_buffer` | `fcs_empty` |
| ← | `hdr_buffer` | `hdr_empty` |
| ← | `ipv4_buffer` | `ipv4_empty` |
| → | `u_roce_ack` | `ack_pkt_done`、`ack_pkt_is_err`、`hdr_rden` |
| → | `hdr_buffer` | `hdr_rden` |
| → | `ipv4_buffer` | `hdr_rden` |
| → | `fcs_buffer` | `hdr_rden` |
| → | `o_stx_axis_*（輸出埠）` | `o_stx_axis_tuser` |

## 原始碼

送出的訊號在這些行被指定：[`ack_pkt_done` L334](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L334)、[`ack_pkt_is_err` L335](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L335)、[`ack_pkt_done` L339](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L339)、[`ack_pkt_is_err` L340](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L340)、[`hdr_rden` L728](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L728)、[`o_stx_axis_tuser` L846](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L846)。
