# `pulse_sync`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › **`pulse_sync`**（`u_tx_vld_pulse_sync`）

原始碼：[`fpga/nv_hsb_ip/misc/pulse_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv)（101 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![pulse_sync block view](pulse_sync.svg)](pulse_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](pulse_sync-logic.md) | 單拍脈衝跨時脈（toggle 式）：來源端每收到一個 `i_src_pulse` 就把 `src_pulse_reg` 翻轉一次 |

## 說明

[pulse_sync.sv#L20–L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L20-L100)：

1. 來源端：每個輸入脈衝讓 `src_pulse_reg` 翻轉一次（toggle）。
2. `data_sync` 2 級同步到目的端。
3. 目的端：偵測同步後的電位變化，輸出一拍脈衝。
4. 兩端都經 `cdc_reset_handshake` 確認 reset 完成；完成前來源端不翻轉、目的端不輸出。

**使用條件**：兩個來源脈衝之間要隔開足夠時間，讓目的端看到每一次翻轉（約 2–3 個目的端時脈）。間隔太短時兩次翻轉互相抵消，**兩個脈衝都會遺失**。檔頭註解也說明：只有來源端在 reset 時，脈衝會遺失。

## 運作

單拍脈衝跨時脈（toggle 式）：來源端每收到一個 `i_src_pulse` 就把 `src_pulse_reg` 翻轉一次；這個電位經同步器到目的端成 `dst_pulse_sync`，目的端再與前一拍比較（XOR），每次翻轉就產生一拍 `o_dst_pulse`。兩端都要等 `u_cdc_reset_handshake` 回報 init_done 才開始動作，避免 reset 放開時的雜訊被當成脈衝。兩個脈衝間隔太近（小於同步延遲）會合併或遺失。

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_cdc_reset_handshake` | [`cdc_reset_handshake`](cdc_reset_handshake.md) |  | [L41](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L41) |
| `src_pulse_to_dst_sync` | [`data_sync`](data_sync.md) |  | [L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L73-L77) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_cdc_reset_handshake` | `本層邏輯` | dst_init_done、src_init_done | `dst_init_done`、`src_init_done` |
| `src_pulse_to_dst_sync` | `本層邏輯` | dst_pulse_sync | `dst_pulse_sync` |
| `其他（輸入）` | `本層邏輯` | i_src_pulse | `i_src_pulse` |
| `本層邏輯` | `其他（輸出）` | o_dst_pulse | `o_dst_pulse` |
| `本層邏輯` | `src_pulse_to_dst_sync` | src_pulse_reg | `src_pulse_reg` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `src_clk` | 輸入 | 1 |
| `src_rst` | 輸入 | 1 |
| `dst_clk` | 輸入 | 1 |
| `dst_rst` | 輸入 | 1 |
| `i_src_pulse` | 輸入 | 1 |
| `o_dst_pulse` | 輸出 | 1 |

## 被誰使用

- [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)：`int_det_sync_inst`
- [`packetizer_top`](../packetizer_top/README.md)：`u_sof_sync`、`u_eof_sync`
- [`virtual_port`](../packetizer_top/virtual_port.md)：`u_in_is_last_sync`
- [`ptp_top`](../ptp_top/README.md)：`u_tx_vld_pulse_sync`
- [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)：`u_pkt_cnt_sync`
