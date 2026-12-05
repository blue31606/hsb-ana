# `dp_pkt_top`：header FSM

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **header FSM**

一個 FSM 服務所有 VP 與 host 埠。IDLE 時 rrarb 選出 VP；LOAD_STS 到 CALC 逐拍讀這個 VP 的設定 word 並算出位址與 header 欄位；到 `fsm_cnt_target` 時做 commit 握手，同時啟動 `dp_pkt`（payload）與 `dp_pkt_hdr`（header）；STORE 回寫狀態 RAM；HDR_WAIT 等共用的 header 產生器空下來。中間封包只讀 7 個 word，而且 commit 可以等上一包快送完時才發生，所以 header 計算與上一包的傳送重疊（見 [performance §3](../system/performance.md#3-hsb-內部的封包間隔逐拍模型)）。紅色是 preempt：有 frame 結束待送時放棄資料封包的計算，讓 metadata 先送。

[![header FSM](dp_pkt_top-fsm.svg)](dp_pkt_top-fsm.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## header FSM（roce_state）

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_config_ram` | `cfg_ram_data`、`cfg_ram_rd_valid` |
| ← | `dp_data_inst` | `crc_idx`、`crc_out`、`crc_valid`、`hif_not_busy_soon`、`sif_tlast`、`unsync`、`unsync_cnt` |
| ← | `u_reg_map` | `ctrl_reg` |
| ← | `hdr_formation` | `hdr_is_busy` |
| ← | `axis_sif_arb` | `sif_gnt`、`sif_gnt_idx_arb` |
| ← | `u_dp_pkt_ts` | `sof_ptp` |
| → | `axis_sif_arb` | `arb_idle`、`sif_req` |
| → | `u_config_ram` | `cfg_ram_rd_en`、`cfg_ram_wr_en`、`cfg_ram_wrdata`、`w_cfg_ram_addr` |
| → | `dp_data_inst` | `crc_in`、`cur_pkt_len`、`pkt_len_en`、`sif_gnt_idx_r`、`sif_tlast_done` |
| → | `hdr_formation` | `hdr_trigger`、`hif_tuser`、`w_hdr_type`、`wr_imm_be`、`wr_imm_pkt_be` |
| → | `u_dp_pkt_ts` | `ram_rd`、`sif_gnt_idx_r` |
| → | `u_reg_map` | `stat_reg` |

### 原始碼

送出的訊號在這些行被指定：[`stat_reg` L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L148)、[`w_cfg_ram_addr` L269](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L269)、[`w_cfg_ram_addr` L272](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L272)、[`w_cfg_ram_addr` L287](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L287)、[`ram_rd` L516](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L516)、[`hif_tuser` L534](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L534)、[`sif_req` L651](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L651)、[`sif_req` L663](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L663)、[`arb_idle` L739](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L739)、[`pkt_len_en` L782](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L782)、[`hdr_trigger` L789](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L789)、[`sif_gnt_idx_r` L792](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L792)、[`sif_tlast_done` L801](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L801)、[`pkt_len_en` L811](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L811)、[`hdr_trigger` L812](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L812)、[`sif_tlast_done` L815](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L815)。
