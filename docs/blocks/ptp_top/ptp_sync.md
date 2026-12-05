# `ptp_sync`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_sync`**（`u_ptp_sync`）

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv)（132 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![ptp_sync block view](ptp_sync.svg)](ptp_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](ptp_sync-logic.md) | 處理收到的 Sync / Follow_Up 訊息。 |

## 運作

處理收到的 Sync / Follow_Up 訊息。IDLE 收到 Sync 時記下序號、來源 port / clock ID、本地收到時間 t2（`{i_sec, i_nano_sec}`）與 correctionField。若是 one-step（`flag[9]` two_step 為 0），Sync 本身就帶 t1，立即輸出 `sync_ld` 並發 `dly_req`（觸發送 Delay_Req）。two-step 時進 SYNC 狀態等 Follow_Up：序號、來源 port、clock ID 都與剛才的 Sync 相符才採用它帶的 t1 與 correctionField，然後輸出 `sync_ld` / `dly_req`；等待中又來新的 Sync 就以新的取代。

## 埠

<details><summary>18 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_sec` | 輸入 | `[47:0]` |
| `i_nano_sec` | 輸入 | `[31:0]` |
| `i_sync_msg_vld` | 輸入 | 1 |
| `i_follow_up_msg_vld` | 輸入 | 1 |
| `i_flag` | 輸入 | `[15:0]` |
| `i_cf_ns` | 輸入 | `[47:0]` |
| `i_timestamp` | 輸入 | `[79:0]` |
| `i_seq_id` | 輸入 | `[15:0]` |
| `i_src_portid` | 輸入 | `[15:0]` |
| `i_src_clkid` | 輸入 | `[63:0]` |
| `o_dly_req` | 輸出 | 1 |
| `o_sync_t1_ts` | 輸出 | `[79:0]` |
| `o_sync_t2_ts` | 輸出 | `[79:0]` |
| `o_sync_cf_ns` | 輸出 | `[47:0]` |
| `o_follow_up_cf_ns` | 輸出 | `[47:0]` |
| `o_sync_ld` | 輸出 | 1 |

</details>

## 被誰使用

- [`ptp_top`](README.md)：`u_ptp_sync`
