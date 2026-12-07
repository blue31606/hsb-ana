# `virtual_port`：資料選段與輸出閘控

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › [`virtual_port`](virtual_port.md) › **資料選段與輸出閘控**

## 概要

從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO；輸出 `tvalid` 要等 FIFO 夠一包、下游正在取，或已有 frame 結尾時才放行，所以 `dp_pkt_top` 取一包時不會斷流。

## 重點

- **寫入端每拍依 `select` 取寬向量的一段**，寫進該 VP 的雙時脈 FIFO。
- **讀出端只在 FIFO 不是 almost empty、下游已在讀取**，或 FIFO 中已有 frame 結尾時放行 `tvalid`。
- **FIFO 設定 `NO_BACKPRESSURE`**，almost full 送回上游（`pack_tready`）。

## 圖

[![資料選段與輸出閘控](virtual_port-flow.svg)](virtual_port-flow.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 寫入端（packetizer 時脈）

**`HOLOLINK_top` 使用 `DYNAMIC_VP = 0`：packetizer 每拍輸出一個寬向量和 `ctrl = {select, commit}`**；`commit && din_valid` 時取 `din[select × VP_SIZE +: VP_SIZE]` 這一段寫進跨時脈 FIFO。FIFO 不對寫入端背壓（`NO_BACKPRESSURE`），上游要看 `almost_full`（約 7/8）停止讀取。

### 讀出端（host 時脈）的閘控

`tvalid` 只有在下列任一條件成立時才放行：

| 條件 | 意義 |
|---|---|
| FIFO 不是 almost empty | 至少有約一包的資料，取一包不會中途斷流 |
| 下游已經在取（ready） | 封包進行中，繼續送 |
| FIFO 裡已有 frame 結尾（`tlast_buffered`） | frame 最後一包不滿一包時也放行 |

`dp_pkt` 在一個封包期間不看 `tvalid`，每拍都把資料當成有效。
