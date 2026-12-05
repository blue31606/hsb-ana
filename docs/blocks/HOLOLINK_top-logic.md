# `HOLOLINK_top`：頂層 glue

位置：[`HOLOLINK_top`](README.md) › **頂層 glue**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：init_done 閘控・MAC 位址・pause 合併

頂層自己的 always / assign：`init_done` 閘控（初始化完成前擋住部分輸出）、裝置 MAC / IP 位址的組合，以及把各 SIF TX 的 pause 請求合併成每個 host 埠一個。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_eeprom_info` | `eeprom_crc_err`、`eeprom_dval`、`eeprom_mac_addr` |
| ← | `其他（輸入埠）` | `endif`、`i_enum_vld`、`i_mac_addr` |
| ← | `u_glb_ctrl` | `hsb_ctrl` |
| ← | `u_ptp_top` | `ptp_frac_nano_sec`、`ptp_tx_axis_tvalid` |
| ← | `u_ptp_apb_cdc` | `ptp_nano_sec_sync_apb`、`ptp_sec_sync_apb`、`ptp_sync_apb_valid` |
| ← | `u_ptp_hif_cdc` | `ptp_sync_hif_valid` |
| ← | `u_tx_stream_buffer` | `tx_pause_req` |
| → | `rx_parser` | `dev_mac_addr` |
| → | `u_rx_ls_parser` | `dev_mac_addr` |
| → | `u_ptp_top` | `dev_mac_addr` |
| → | `u_dp_pkt_top` | `dev_mac_addr` |
| → | `u_pause_gen` | `dev_mac_addr`、`host_pause_req` |
| → | `其他（輸出埠）` | `i_ptp_sec`、`o_init_done` |
| → | `u_init_done_sync` | `init_done` |

## 原始碼

送出的訊號在這些行被指定：[`init_done` L567](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L567)、[`init_done` L576](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L576)、[`o_init_done` L581](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L581)、[`dev_mac_addr` L847](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L847)、[`dev_mac_addr` L866](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L866)、[`host_pause_req` L1730](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1730)、[`host_pause_req` L1733](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1733)。
