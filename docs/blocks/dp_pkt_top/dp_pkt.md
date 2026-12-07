# `dp_pkt`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **`dp_pkt`**（`dp_data_inst`）

## 功能綜觀

每個 host 埠一份的 payload 切割器，位於 `dp_pkt_top` 內。

 header FSM 決定好要送哪個輸入、送多長後，從該輸入讀出這個長度的資料作為封包 payload，產生 tlast；同時接續計算該輸入整個 frame 的 CRC，並追蹤輸入是否失去 frame 同步。

## 方塊圖

[![dp_pkt block view](dp_pkt.svg)](dp_pkt.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `frame_crc_inst` | [`lfsr_hc`](../lib/lfsr_hc.md) | 並行 CRC 計算：對 payload 每拍更新 CRC，結果（`o_crc`）供 metadata 封包回報 frame CRC。 |
| 本層邏輯：本層邏輯 | — | dp_pkt 的封包長度控制與 CRC 接力。 |

### `frame_crc_inst`（lfsr_hc）

並行 CRC 計算：對 payload 每拍更新 CRC，結果（`o_crc`）供 metadata 封包回報 frame CRC。

### 本層邏輯：本層邏輯

dp_pkt 的封包長度控制與 CRC 接力。(1) 每次 `i_pkt_len_en`（header FSM 決定好要送哪個 VP、送多長）時鎖存授權輸入 `gnt_idx` 與 `pkt_len`，`pkt_active` 拉起，開始從該輸入搬資料；`pkt_cnt` 每拍加一，數到 `pkt_len` 就結束這個封包。(2) 來源資料比預定長度早結束（輸入 `tlast` 先到）時，剩下的拍數用 padding 補滿（`pkt_pad`，不再對上游 ready），並記下 `sif_tlast` 給上層、`unsync` 與補了幾拍（`unsync_cnt`），表示這個 frame 與封包邊界沒對齊。(3) CRC 是跨封包接力計算的：開始一個封包時先載入上次存下的該 VP CRC（`i_crc`，`crc_ld` 延遲兩拍等索引就緒），之後每個非 padding 的有效 beat 用 `frame_crc_inst` 前進；`o_crc` / `o_crc_idx` / `o_crc_valid` 把結果寫回該 VP 的狀態，供下一個封包接續。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `WIDE_DATA`

`WIDE_DATA = 1` 時封包長度換算 page 數不進位；`0` 時長度低位不為 0 就多算一個 page。

只改變本模組自己邏輯的條件：`WIDE_DATA`、以上條件都不成立（`else`）。

## 相關

被誰使用：[`dp_pkt_top`](README.md)（`dp_data_inst`）
