# `pause_gen`

位置：[`HOLOLINK_top`](../README.md) › **`pause_gen`**（`u_pause_gen`）

## 功能綜觀

每個 host 埠一份，在 `tx_stream_buffer` 要求時產生 Ethernet PAUSE 訊框（802.3x），送往 `eth_pkt`。請求持續時，每送出一次就倒數 quanta 對應的時間，數完再送下一次；請求解除（`i_start` 下降）時立即再送一次 PAUSE 以恢復傳輸。

## 方塊圖

[![pause_gen block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `pause_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) | 把 PAUSE 封包（目的 MAC `01-80-C2-00-00-01`、opcode、quanta 等）從向量轉成 AXIS 拍輸出。 |
| 本層邏輯：本層邏輯 | — | 產生 Ethernet PAUSE 訊框的控制。 |

### `pause_to_axis`（vec_to_axis）

把 PAUSE 封包（目的 MAC `01-80-C2-00-00-01`、opcode、quanta 等）從向量轉成 AXIS 拍輸出。

### 本層邏輯：本層邏輯

產生 Ethernet PAUSE 訊框的控制。`i_start` 上升時（且目前不忙）IDLE → LOAD → CNT_QUANTA：`en_pause` 拉起，由 `pause_to_axis` 送出 PAUSE 封包，並倒數 pause quanta，數完到 DONE。`i_start` 下降沿時進 RESUME_TRAFFIC：再送一次（quanta = 0 的）PAUSE 讓對方立即恢復傳送。另外統計每秒送了幾次 PAUSE：`heartbeat`（每秒一次的脈衝）經三級同步，上升沿時把 `pause_cnt` 存到 `pause_per_sec_cnt` 並歸零；每次離開 IDLE 就加一。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_pause_gen`）
