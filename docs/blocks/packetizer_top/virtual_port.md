# `virtual_port`

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **`virtual_port`**（`bypass_vp`）

## 功能綜觀

Virtual Port（VP）：把資料路徑的輸出累積成 `VP_SIZE` 單位寫入雙時脈 FIFO，從感測器時脈跨到 host 時脈輸出。

寫入方式由 `DYNAMIC_VP` 決定（固定大小或可變長度累積）。輸出端在 FIFO 內有完整 frame 結尾或資料足夠時才放行，並回報 almost-full / empty 給上游做背壓。

## 方塊圖

[![virtual_port block view](virtual_port.svg)](virtual_port.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_in_is_last_sync` | [`pulse_sync`](../lib/pulse_sync.md) | 寫入端寫入 frame 最後一筆時產生脈衝，同步到輸出時脈，讓輸出閘控知道 FIFO 內已有完整 frame 結尾。 |
| `axis_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | VP 的雙時脈 FIFO：SIF 時脈寫入、HIF 時脈讀出，並把 `VP_SIZE` 寬度轉成輸出寬度。 |
| 本層邏輯：寫入選擇 | — | 從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO |
| 本層邏輯：輸出閘控 | — | 從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO |

### `u_in_is_last_sync`（pulse_sync）

寫入端寫入 frame 最後一筆時產生脈衝，同步到輸出時脈，讓輸出閘控知道 FIFO 內已有完整 frame 結尾。

### `axis_buffer`（axis_buffer）

VP 的雙時脈 FIFO：SIF 時脈寫入、HIF 時脈讀出，並把 `VP_SIZE` 寬度轉成輸出寬度。

### 本層邏輯：寫入選擇

從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO；輸出 `tvalid` 要等 FIFO 夠一包、下游正在取，或已有 frame 結尾時才放行，所以 `dp_pkt_top` 取一包時不會斷流。

詳細說明見「[寫入選擇](virtual_port-flow.md)」。

### 本層邏輯：輸出閘控

從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO；輸出 `tvalid` 要等 FIFO 夠一包、下游正在取，或已有 frame 結尾時才放行，所以 `dp_pkt_top` 取一包時不會斷流。

詳細說明見「[輸出閘控](virtual_port-flow.md)」。

## 運作機制

各機制的說明頁：

- [資料選段與輸出閘控](virtual_port-flow.md)：從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO

FIFO 大小：

`AE_FLAG` 約等於一個封包的 payload（MTU 扣掉 79 byte header 預留），所以 FIFO 能放約 2 個封包的資料，almost-full 在 7/8。FIFO 設定 `NO_BACKPRESSURE = 1`，不對寫入端背壓；上游看 `almost_full`（`pack_tready`）停止讀取。排序網路管線約 `PACK_PIPE_COUNT + 3` 拍。

輸出閘控：`tvalid` 只在「FIFO 不是 almost empty」「下游 ready」「FIFO 中已有完整 frame 結尾（`tlast_buffered`）」三者之一成立時放行。效果是 `dp_pkt_top` 在一個封包內不會斷流，除非 frame 已經結束。

`o_axis_tkeep` 固定全 1、`o_axis_tuser` 固定 0：frame 最後一個輸出 word 若未填滿，多出的 byte 仍標成有效，長度由 `dp_pkt_top` 依設定計算。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `DYNAMIC_VP`

| 值 | RTL 行為 |
|---|---|
| `1`（Dynamic VP） | `ctrl = {len, start}`：每拍從 `din` 的 `start × RESOLUTION` 位置取 `len × RESOLUTION` 位元，左移接到累積中的資料後面（`cnt` 記錄已累積位元數）；累積滿 `VP_SIZE` 才寫一筆到 FIFO，超出的部分留在 `vp_buffer` 給下一筆。 |
| `0`（Static VP） | `ctrl = {select, commit}`：`commit` 為 1 時把 `din[select × VP_SIZE +: VP_SIZE]` 整段寫入 FIFO；每筆寫入大小固定為 `VP_SIZE`。 |

兩種模式後面的 `axis_buffer`（雙時脈、`NO_BACKPRESSURE = 1`）與 tlast 計數相同。`HOLOLINK_top` 傳入 `PACK_DYN_VP = 0`；`packetizer_top` 的 bypass 路徑也固定 `DYNAMIC_VP = 0`。

只改變本模組自己邏輯的條件：`DYNAMIC_VP==1`、以上條件都不成立（`else`）。

設定值：

- `DYNAMIC_VP` 預設 `0`
- `packetizer` 的 `vp_inst` 傳入 `DYNAMIC_VP`
- `packetizer_static` 的 `u_vp` 傳入 `0`
- `packetizer_top` 的 `bypass_vp` 傳入 `0`

### `DSP_SHIFT`

只在 `DYNAMIC_VP = 1` 時有作用，決定左移器的實作：

| 值 | RTL 行為 |
|---|---|
| `1` | 低 4 位移量用乘法 `din × 2^shift[3:0]`（對應到 DSP），高位移量用 16 位元一步的移位。 |
| `0` | 先用 `select` 取出 `din` 中 `2 × VP_SIZE` 寬的一段，再用一般移位器移 `shift[$clog2(VP_SIZE):0]`。 |

只改變本模組自己邏輯的條件：`DSP_SHIFT == 1`、以上條件都不成立（`else`）。

設定值：

- `DSP_SHIFT` 預設 `1`

## 相關

被誰使用：[`packetizer`](packetizer.md)（`vp_inst`）；[`packetizer_static`](packetizer_static.md)（`u_vp`）；[`packetizer_top`](README.md)（`bypass_vp`）
