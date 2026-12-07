# `packetizer`：排程與設定 RAM

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › [`packetizer`](packetizer.md) › **排程與設定 RAM**

## 概要

**排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列**，每一列決定這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 `PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 [packetizer_raw10](../timing/packetizer_raw10.svg)。

## 重點

- 排程由三組 16 列的 RAM（SORT、CLEAR、VP）與 `pack_ctrl` 定義，FSM 依序執行 0 到 `max_addr` 列。
- **每一列由 `ld_arr` 決定是否讀入新的輸入拍**，SORT / CLEAR RAM 決定位元組排列，VP RAM 決定寫到哪個 VP。
- **`ld_arr` 某列為 0 時**，該列不讀輸入（`o_axis_tready` 為 0）。
- 寫 RAM 時重新載入 `ld_arr` 的移位暫存器。

## 圖

[![排程與設定 RAM](packetizer-prog.svg)](packetizer-prog.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 控制暫存器 `pack_ctrl`（0x0100_000C）

| 位元 | 欄位 | 意義 |
|---|---|---|
| [15:0] | `ld_arr` | 每一列是否讀入新的輸入拍（bit k = 第 k 列） |
| [16] | `pad_enable` | frame 結尾補齊 |
| [17] | `duplicate` | 每一拍同時寫到所有 VP |
| [23:20] | `max_addr` | 排程的最後一列（0–15），到了繞回 0 |
| [27:24] | `latency` | 開始輸出前先累積幾拍歷史 |
| [28] | 致能 | 0 = bypass（資料原樣通過） |

### 設定 RAM 的寫法

`pack_ram_addr`（0x04）[15:4] 選 RAM、[3:0] 選列；寫 `pack_ram_data`（0x08）一次寫入一個 RAM 的一列 32 bit。三組 RAM 依序排成 CLEAR、SORT、VP，每個 32 bit × 16 列。
順序：先寫 `pack_ctrl`，再逐列寫 RAM——每次寫 RAM 都會重新載入 `ld_arr` 的移位暫存器，所以串流進行中改 RAM 會打亂排程。

### 每一列發生什麼

1. **排程 FSM 在列 `r`**：若 `ld_arr[r]` = 1，讀進一拍新的輸入，歷史管線往前推一格；否則這一列不讀（輸入端 stall）。
2. **SORT RAM 第 `r` 列**：每個歷史拍內的位元怎麼重新排列（例如 RAW10 解包）。
3. CLEAR RAM 第 `r` 列（延遲 `PACK_PIPE_COUNT` 拍對齊）：每個輸出單位要從哪一個歷史拍取。
4. **VP RAM 第 `r` 列**：這一拍的結果屬於哪個 VP（`select`），是否 commit 寫入。
5. 列號加一，到 `max_addr` 繞回 0。一個 line 結束時，若 `latency` ≠ 0 進 WAIT2，不讀輸入、把歷史排空。

## 相關

- 本頁也說明上層 [`packetizer_top`](README.md) 的「排程 FSM」。
