# `pulse_sync`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › **`pulse_sync`**（`u_tx_vld_pulse_sync`）

## 功能綜觀

單拍脈衝跨時脈：來源端每個脈衝把一個電位翻轉，翻轉後的電位經同步器送到目的端，目的端偵測變化還原成單拍脈衝。

原始碼：[`fpga/nv_hsb_ip/misc/pulse_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv)（101 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![pulse_sync block view](pulse_sync.svg)](pulse_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_cdc_reset_handshake` | [`cdc_reset_handshake`](cdc_reset_handshake.md) | 兩端 reset 解除的握手：兩邊都完成後才開始傳遞脈衝。 |
| `src_pulse_to_dst_sync` | [`data_sync`](data_sync.md) | 來源端每個脈衝翻轉一次電位（toggle），這個同步器把電位送到目的時脈，目的端偵測變化還原成脈衝。 |
| 本層邏輯「本層邏輯」 | — | 單拍脈衝跨時脈（toggle 式）：來源端每收到一個 `i_src_pulse` 就把 `src_pulse_reg` 翻轉一次 |

### `u_cdc_reset_handshake`（cdc_reset_handshake）

兩端 reset 解除的握手：兩邊都完成後才開始傳遞脈衝。

- 輸出送往：本層邏輯「本層邏輯」（dst_init_done、src_init_done）
- 原始碼：[L41](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L41)

### `src_pulse_to_dst_sync`（data_sync）

來源端每個脈衝翻轉一次電位（toggle），這個同步器把電位送到目的時脈，目的端偵測變化還原成脈衝。

- 輸入來自：本層邏輯「本層邏輯」（src_pulse_reg）
- 輸出送往：本層邏輯「本層邏輯」（dst_pulse_sync）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`
- 原始碼：[L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L73-L77)

### 本層邏輯「本層邏輯」

單拍脈衝跨時脈（toggle 式）：來源端每收到一個 `i_src_pulse` 就把 `src_pulse_reg` 翻轉一次；這個電位經同步器到目的端成 `dst_pulse_sync`，目的端再與前一拍比較（XOR），每次翻轉就產生一拍 `o_dst_pulse`。兩端都要等 `u_cdc_reset_handshake` 回報 init_done 才開始動作。兩個脈衝間隔小於同步延遲時，兩次翻轉互相抵消。

- 輸入來自：`u_cdc_reset_handshake`（dst_init_done、src_init_done）；`src_pulse_to_dst_sync`（dst_pulse_sync）；本模組的輸入埠（i_src_pulse）
- 輸出送往：本模組的輸出埠（o_dst_pulse）；`src_pulse_to_dst_sync`（src_pulse_reg）
- 詳細說明：[本層邏輯](pulse_sync-logic.md)

## 運作細節

1. 來源端：每個輸入脈衝讓 `src_pulse_reg` 翻轉一次（toggle）。
2. `data_sync` 2 級同步到目的端。
3. 目的端：偵測同步後的電位變化，輸出一拍脈衝。
4. 兩端都經 `cdc_reset_handshake` 確認 reset 完成；完成前來源端不翻轉、目的端不輸出。

兩個來源脈衝的間隔小於目的端看到一次翻轉所需的時間（約 2–3 個目的端時脈）時，兩次翻轉互相抵消，目的端不產生脈衝。檔頭註解也說明：只有來源端在 reset 時，脈衝會遺失。

## 參考

<details markdown="1"><summary>連線明細（5）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_cdc_reset_handshake` | `本層邏輯` | dst_init_done、src_init_done | `dst_init_done`、`src_init_done` |
| `src_pulse_to_dst_sync` | `本層邏輯` | dst_pulse_sync | `dst_pulse_sync` |
| `其他（輸入）` | `本層邏輯` | i_src_pulse | `i_src_pulse` |
| `本層邏輯` | `其他（輸出）` | o_dst_pulse | `o_dst_pulse` |
| `本層邏輯` | `src_pulse_to_dst_sync` | src_pulse_reg | `src_pulse_reg` |

</details>

<details markdown="1"><summary>埠（6）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `src_clk` | 輸入 | 1 |
| `src_rst` | 輸入 | 1 |
| `dst_clk` | 輸入 | 1 |
| `dst_rst` | 輸入 | 1 |
| `i_src_pulse` | 輸入 | 1 |
| `o_dst_pulse` | 輸出 | 1 |

</details>

被誰使用：[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`int_det_sync_inst`）；[`packetizer_top`](../packetizer_top/README.md)（`u_sof_sync`、`u_eof_sync`）；[`virtual_port`](../packetizer_top/virtual_port.md)（`u_in_is_last_sync`）；[`ptp_top`](../ptp_top/README.md)（`u_tx_vld_pulse_sync`）；[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`u_pkt_cnt_sync`）
