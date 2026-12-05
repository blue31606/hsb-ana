# `pulse_sync`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/misc/pulse_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv)（101 行）。上層：[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`int_det_sync_inst`）、[`packetizer_top`](../packetizer_top/README.md)（`u_sof_sync`、`u_eof_sync`）、[`virtual_port`](../packetizer_top/virtual_port.md)（`u_in_is_last_sync`）、[`ptp_top`](../ptp_top/README.md)（`u_tx_vld_pulse_sync`）、[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`u_pkt_cnt_sync`）。行為說明見 [lib](../../modules/lib.md)。

[![pulse_sync block view](pulse_sync.svg)](pulse_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_cdc_reset_handshake` | `cdc_reset_handshake` |  | [L41](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L41) | [cdc_reset_handshake](cdc_reset_handshake.md) |
| `src_pulse_to_dst_sync` | `data_sync` |  | [L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L73-L77) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_cdc_reset_handshake` | `本層邏輯` | dst_init_done, src_init_done | `dst_init_done`、`src_init_done` |
| `src_pulse_to_dst_sync` | `本層邏輯` | dst_pulse_sync | `dst_pulse_sync` |
| `其他（輸入）` | `本層邏輯` | i_src_pulse | `i_src_pulse` |
| `本層邏輯` | `其他（輸出）` | o_dst_pulse | `o_dst_pulse` |
| `本層邏輯` | `src_pulse_to_dst_sync` | src_pulse_reg | `src_pulse_reg` |

</details>
