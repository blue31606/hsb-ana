# `ctrl_bus_evt_int`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv)（416 行）。上層：[`rx_ls_parser`](README.md)（`u_evt_int`）。行為說明見 [event](../../modules/event.md)。

[![ctrl_bus_evt_int block view](ctrl_bus_evt_int.svg)](ctrl_bus_evt_int.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `data_glitch_filter` | `data_sync` |  | [L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L89-L91) |  |
| `u_reg_map` | `s_apb_reg` |  | [L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L105-L110) | [s_apb_reg](../lib/s_apb_reg.md) |
| `fsm_timeout_sync_inst` | `data_sync` |  | [L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L165-L167) |  |
| `int_det_sync_inst` | `pulse_sync` | for `gen_int_det_sync`（j<W_EVENT） | [L240](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L240) | [pulse_sync](../lib/pulse_sync.md) |
| `timeout_sync_inst` | `data_sync` |  | [L251](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L251-L253) |  |
| `evt_vec_timeout_sync_inst` | `data_sync` |  | [L260](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L260-L262) |  |
| `u_ctrl_bus_evt_fsm` | `ctrl_bus_evt_fsm` |  | [L269](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L269-L271) | [ctrl_bus_evt_fsm](ctrl_bus_evt_fsm.md) |
| `u_ctrl_evt_fifo` | `sc_fifo` |  | [L309](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L309-L313) |  |
| `int_to_axis` | `vec_to_axis` |  | [L389](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L389-L394) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `int_to_axis` | `本層邏輯` | axis | `axis_is_busy` |
| `u_reg_map` | `其他（輸出）` | 4 條訊號 | `o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port` |
| `u_reg_map` | `o_int_axis_tx_*（輸出）` | o_int_axis_tx_tuser | `o_int_axis_tx_tuser` |
| `u_reg_map` | `timeout_sync_inst` | timeout | `timeout` |
| `u_reg_map` | `data_glitch_filter` | w_evt_vec | `w_evt_vec` |
| `u_ctrl_evt_fifo` | `本層邏輯` | 7 條訊號 | `evt_fifo_aempty`、`evt_fifo_afull`、`evt_fifo_empty`、`evt_fifo_full`、`evt_fifo_over`、`evt_fifo_rdval`、`evt_fifo_under` |
| `u_ctrl_evt_fifo` | `int_to_axis` | axis_data_be | `axis_data_be` |
| `其他（輸入）` | `data_glitch_filter` | w_evt_vec | `w_evt_vec` |
| `data_glitch_filter` | `本層邏輯` | evt_vec_sync | `evt_vec_sync` |
| `u_ctrl_bus_evt_fsm` | `evt_vec_timeout_sync_inst` | evt_vec_timeout | `evt_vec_timeout` |
| `evt_vec_timeout_sync_inst` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ctrl_bus_evt_fsm` | `fsm_timeout_sync_inst` | fsm_error, fsm_timeout | `fsm_error`、`fsm_timeout` |
| `fsm_timeout_sync_inst` | `u_reg_map` | stat_reg | `stat_reg` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `APB（輸入）` | `u_ctrl_bus_evt_fsm` | APB | `i_apb_m2s_ram` |
| `其他（輸入）` | `u_ctrl_evt_fifo` | evt_fifo_wrdata | `evt_fifo_wrdata` |
| `int_det_sync_inst` | `u_ctrl_bus_evt_fsm` | int_det_sync | `int_det_sync` |
| `u_ctrl_bus_evt_fsm` | `APB（輸出）` | APB | `o_apb_m2s` |
| `int_to_axis` | `o_int_axis_tx_*（輸出）` | axis | `o_int_axis_tx_tdata`、`o_int_axis_tx_tkeep`、`o_int_axis_tx_tlast`、`o_int_axis_tx_tvalid` |
| `timeout_sync_inst` | `u_ctrl_bus_evt_fsm` | timeout_sync | `timeout_sync` |
| `本層邏輯` | `u_ctrl_evt_fifo` | evt_fifo_rden | `evt_fifo_rden` |
| `本層邏輯` | `int_det_sync_inst` | int_det_apb | `int_det_apb` |
| `本層邏輯` | `其他（輸出）` | o_pld_len | `o_pld_len` |
| `本層邏輯` | `int_to_axis` | trigger | `trigger` |

</details>
