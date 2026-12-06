# `axis_buffer`：路徑與 WAIT2SEND

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › **路徑與 WAIT2SEND**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`axis_buffer`](axis_buffer.md)。

## 概要

寬度只在兩端轉換（輸入端放寬、輸出端縮窄），中間 FIFO 可單時脈或跨時脈；`WAIT2SEND` 用寫入與讀出兩端的封包計數判斷FIFO 裡有沒有完整封包。

## 重點

- 輸入端 gearbox 放寬到 `CENTER_WIDTH`，輸出端 gearbox 縮回 `OUT_WIDTH`；中間 FIFO 為同時脈或雙時脈。
- `WAIT2SEND = 1` 時，讀出端在 FIFO 中有完整封包後才開始讀。
- 完整封包數由寫入端的封包計數（Gray code）經同步器送到讀出端比較。

## 圖

[![路徑與 WAIT2SEND](axis_buffer-path.svg)](axis_buffer-path.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 寬度轉換與 FIFO

輸入 → `u_axis_in_gearbox`（`IN_WIDTH` → `CENTER_WIDTH`，放寬）→ FIFO（同時脈或跨時脈，深度 `BUF_DEPTH`）→ `u_axis_out_gearbox`（`CENTER_WIDTH` → `OUT_WIDTH`，縮窄）→ 輸出。中間存 `{tlast, tuser, tkcnt, tdata}`，`tkeep` 壓成「最後有效 byte 的索引」以省寬度。

### WAIT2SEND

- 寫入端每寫完一包（含 `tlast` 的那拍）封包計數加一，以 Gray code 經 `u_pkt_cnt_sync` 跨到讀出端。
- 讀出端比較「已寫入封包數」與「已讀出封包數」，不同才表示 FIFO 裡有完整封包可讀（`packet_available`）。
- 所以輸出一定是整包連續送出，不會在封包中間因為 FIFO 空而斷流——下游（例如 MAC）若不能容忍封包內空拍，就要開 `WAIT2SEND`。

### 固定延遲（`LATENCY_CNT`）

讀出端在 FIFO 空或剛送完一包時進入等待，計數到 `LATENCY_CNT` 拍才讀；之後的封包用 `latency_buffer` 記下的偏移接續，使封包之間維持固定間隔。
