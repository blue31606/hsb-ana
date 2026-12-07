# `ptp_sync`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_sync`**（`u_ptp_sync`）

## 功能綜觀

**處理 Sync / Follow_Up，位於 `ptp_top` 內。** 記下本地接收時間 t2 與 master 送出時間 t1（one-step 取自 Sync、two-step 取自 Follow_Up），首次同步時要求 `ptp_timer` 直接載入時間；E2E 模式下觸發 Delay_Req。

## 方塊圖

[![ptp_sync block view](ptp_sync.svg)](ptp_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**處理收到的 Sync / Follow_Up 訊息。** IDLE 收到 Sync 時記下序號、來源 port / clock ID、本地收到時間 t2（`{i_sec, i_nano_sec}`）與 correctionField。若是 one-step（`flag[9]` two_step 為 0），Sync 本身就帶 t1，立即輸出 `sync_ld` 並發 `dly_req`（觸發送 Delay_Req）。two-step 時進 SYNC 狀態等 Follow_Up：序號、來源 port、clock ID 都與剛才的 Sync 相符才採用它帶的 t1 與 correctionField，然後輸出 `sync_ld` / `dly_req`；等待中又來新的 Sync 就以新的取代。

## 相關

被誰使用：[`ptp_top`](README.md)（`u_ptp_sync`）
