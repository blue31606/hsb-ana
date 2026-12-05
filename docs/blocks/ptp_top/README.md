# `ptp_top`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv)（516 行）。上層：[`HOLOLINK_top`](../README.md)（`u_ptp_top`）。行為說明見 [ptp](../../modules/ptp.md)。

[![ptp_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L196-L202) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_tx_vld_pulse_sync` | `pulse_sync` |  | [L277](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L277) | [pulse_sync](../lib/pulse_sync.md) |
| `u_ptp_ingress` | `ptp_ingress` |  | [L291](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L291-L297) | [ptp_ingress](ptp_ingress.md) |
| `u_ptp_parser` | `ptp_parser` |  | [L316](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L316-L318) |  |
| `u_ptp_timer` | `ptp_timer` |  | [L345](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L345-L351) |  |
| `u_ptp_sync` | `ptp_sync` |  | [L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L370) |  |
| `u_ptp_dly` | `ptp_dly` |  | [L394](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L394-L397) | [ptp_dly](ptp_dly.md) |
| `u_ptp_calc` | `ptp_calc` |  | [L439](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L439-L442) | [ptp_calc](ptp_calc.md) |
| `u_dpll` | `dpll` |  | [L470](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L470-L472) |  |
| `u_ptp_egress` | `ptp_egress` |  | [L489](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L489-L495) | [ptp_egress](ptp_egress.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_ptp_parser` | `u_ptp_sync` | src_por_*<br/>＋cf_ns 等 7 條 | `cf_ns`、`flag`、`follow_up_msg_vld`、`seq_id`、`src_clkid`、`src_portid`、`sync_msg_vld`、`timestamp` |
| `u_ptp_parser` | `u_ptp_dly` | req_src_por_*、src_por_*<br/>＋cf_ns 等 10 條 | `cf_ns`、`dly_resp_msg_vld`、`pdly_req_msg_vld`、`pdly_resp_follow_up_msg_vld`、`pdly_resp_msg_vld`、`req_src_portid`、`req_src_portidentity`、`seq_id` …（共 12） |
| `u_reg_map` | `u_ptp_calc` | avg_fact 等 4 條 | `avg_fact`、`dly_asymm`、`is_1588_p2p`、`is_gPTP` |
| `u_reg_map` | `u_dpll` | dpll_cfg1 等 5 條 | `dpll_cfg1`、`dpll_cfg1_en`、`dpll_cfg2`、`dpll_cfg2_en`、`dpll_en` |
| `u_reg_map` | `u_ptp_dly` | is_1588_e2e 等 4 條 | `is_1588_e2e`、`is_1588_p2p`、`is_gPTP`、`ptp_domain` |
| `u_reg_map` | `u_ptp_parser` | is_gPTP、ptp_domain | `is_gPTP`、`ptp_domain` |
| `u_ptp_dly` | `u_ptp_calc` | dly_cf_ns 等 7 條 | `dly_cf_ns`、`dly_follow_up_cf_ns`、`dly_ld`、`dly_t1_ts`、`dly_t2_ts`、`dly_t3_ts`、`dly_t4_ts` |
| `u_ptp_dly` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_sync` | `u_ptp_dly` | dly_req | `dly_req` |
| `u_dpll` | `u_ptp_timer` | fa_adj、fa_adj_vld | `fa_adj`、`fa_adj_vld` |
| `u_dpll` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_sync` | `u_ptp_calc` | follow_up_cf_ns 等 5 條 | `follow_up_cf_ns`、`sync_cf_ns`、`sync_ld`、`sync_t1_ts`、`sync_t2_ts` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_ptp_ingress` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `其他（輸入）` | `u_ptp_dly` | i_dev_mac_addr | `i_dev_mac_addr` |
| `其他（輸入）` | `u_ptp_timer` | i_enable | `i_enable` |
| `其他（輸入）` | `u_tx_vld_pulse_sync` | i_ptp_tx_ts_vld | `i_ptp_tx_ts_vld` |
| `u_ptp_timer` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_timer` | `u_ptp_calc` | ip_dly_asymm | `ip_dly_asymm` |
| `u_ptp_calc` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_calc` | `本層邏輯` | mean_dly_vld | `mean_dly_vld` |
| `u_ptp_timer` | `u_ptp_sync` | nano_sec、sec | `nano_sec`、`sec` |
| `u_ptp_timer` | `u_ptp_dly` | nano_sec 等 3 條 | `nano_sec`、`pps`、`sec` |
| `u_ptp_timer` | `其他（輸出）` | o_frac_nano_sec 等 4 條 | `o_frac_nano_sec`、`o_nano_sec`、`o_pps`、`o_sec` |
| `u_ptp_egress` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_ptp_calc` | `u_dpll` | ofm、ofm_vld | `ofm`、`ofm_vld` |
| `u_ptp_ingress` | `u_ptp_parser` | ptp_rx_axis_*<br/>＋ptp_rx_data、ptp_rx_vld | `ptp_rx_axis_tuser`、`ptp_rx_data`、`ptp_rx_vld` |
| `u_ptp_dly` | `u_ptp_egress` | ptp_tx_data 等 3 條 | `ptp_tx_data`、`ptp_tx_len`、`ptp_tx_vld` |
| `u_ptp_sync` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ptp_sync` | `u_ptp_timer` | sync_ld、sync_t1_ts | `sync_ld`、`sync_t1_ts` |
| `u_tx_vld_pulse_sync` | `u_ptp_dly` | tx_ts_vld_sync | `tx_ts_vld_sync` |
| `本層邏輯` | `u_ptp_calc` | first_dly_rx_dpll_en、first_sync_rx_dpll_en | `first_dly_rx_dpll_en`、`first_sync_rx_dpll_en` |
| `本層邏輯` | `u_ptp_timer` | latch_sync | `latch_sync` |
| `本層邏輯` | `其他（輸出）` | o_ptp_en_sync_rx | `o_ptp_en_sync_rx` |

</details>

## 本目錄的其他頁面

- [`ptp_ingress`](ptp_ingress.md)
- [`ptp_dly`](ptp_dly.md)
- [`ptp_calc`](ptp_calc.md)
- [`ptp_egress`](ptp_egress.md)
