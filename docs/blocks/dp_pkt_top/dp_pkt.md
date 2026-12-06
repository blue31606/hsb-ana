# `dp_pkt`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **`dp_pkt`**（`dp_data_inst`）

## 功能綜觀

每個 host 埠一份的 payload 切割器，位於 `dp_pkt_top` 內。

 header FSM 決定好要送哪個輸入、送多長後，從該輸入讀出這個長度的資料作為封包 payload，產生 tlast；同時接續計算該輸入整個 frame 的 CRC，並追蹤輸入是否失去 frame 同步。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv)（262 行）。分類：資料路徑・緩衝。

## 方塊圖

[![dp_pkt block view](dp_pkt.svg)](dp_pkt.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `frame_crc_inst` | [`lfsr_hc`](../lib/lfsr_hc.md) | 並行 CRC 計算：對 payload 每拍更新 CRC，結果（`o_crc`）供 metadata 封包回報 frame CRC。 |
| 本層邏輯「本層邏輯」 | — | dp_pkt 的封包長度控制與 CRC 接力。 |

### `frame_crc_inst`（lfsr_hc）

並行 CRC 計算：對 payload 每拍更新 CRC，結果（`o_crc`）供 metadata 封包回報 frame CRC。

- 輸入來自：本層邏輯「本層邏輯」（crc_axis_*、＋crc_in）
- 輸出送往：本層邏輯「本層邏輯」（crc_out）
- 參數：`DATA_WIDTH = W_DATA`
- 原始碼：[L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L218-L220)

### 本層邏輯「本層邏輯」

dp_pkt 的封包長度控制與 CRC 接力。(1) 每次 `i_pkt_len_en`（header FSM 決定好要送哪個 VP、送多長）時鎖存授權輸入 `gnt_idx` 與 `pkt_len`，`pkt_active` 拉起，開始從該輸入搬資料；`pkt_cnt` 每拍加一，數到 `pkt_len` 就結束這個封包。(2) 來源資料比預定長度早結束（輸入 `tlast` 先到）時，剩下的拍數用 padding 補滿（`pkt_pad`，不再對上游 ready），並記下 `sif_tlast` 給上層、`unsync` 與補了幾拍（`unsync_cnt`），表示這個 frame 與封包邊界沒對齊。(3) CRC 是跨封包接力計算的：開始一個封包時先載入上次存下的該 VP CRC（`i_crc`，`crc_ld` 延遲兩拍等索引就緒），之後每個非 padding 的有效 beat 用 `frame_crc_inst` 前進；`o_crc` / `o_crc_idx` / `o_crc_valid` 把結果寫回該 VP 的狀態，供下一個封包接續。

- 輸入來自：`frame_crc_inst`（crc_out）；埠 `i_axis_*`（i_axis_*）；本模組的輸入埠（i_tlast_done_*、＋i_crc 等 4 條）
- 輸出送往：`frame_crc_inst`（crc_axis_*、＋crc_in）；埠 `o_axis_*`（o_axis_*）；本模組的輸出埠（o_crc 等 6 條）；埠 `o_*`（o_*）
- 詳細說明：[本層邏輯](dp_pkt-logic.md)

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `WIDE_DATA`

`WIDE_DATA = 1` 時封包長度換算 page 數不進位；`0` 時長度低位不為 0 就多算一個 page。

只有宣告、assign 或 always 的分支：

- `WIDE_DATA`：[L187–L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L187-L189)
- 以上條件都不成立（`else`）：[L189–L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L189-L191)

## 參考

<details markdown="1"><summary>參數（6）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `64` |  |
| `W_KEEP` | `8` |  |
| `N_INPT` | `4` |  |
| `W_INPT` | `$clog2(N_INPT) + 1` |  |
| `MTU` | `1500` |  |
| `W_CNT` | `$clog2(MTU)+1` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt_top`](README.md) | [`dp_data_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L159) | `W_DATA = W_DATA`、`W_KEEP = W_KEEP`、`N_INPT = N_INPT`、`MTU = MTU` |

</details>

<details markdown="1"><summary>連線明細（8）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `frame_crc_inst` | `本層邏輯` | crc_out | `crc_out` |
| `i_axis_*（輸入）` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata` |
| `i_axis_*（輸入）` | `本層邏輯` | i_axis_* | `i_axis_tlast` |
| `其他（輸入）` | `本層邏輯` | i_tlast_done_*<br/>＋i_crc 等 4 條 | `i_crc`、`i_gnt_idx`、`i_pkt_len`、`i_pkt_len_en`、`i_tlast_done` |
| `本層邏輯` | `frame_crc_inst` | crc_axis_*<br/>＋crc_in | `crc_axis_tdata`、`crc_in` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `本層邏輯` | `其他（輸出）` | o_crc 等 6 條 | `o_crc`、`o_crc_idx`、`o_crc_valid`、`o_hif_not_busy_soon`、`o_unsync`、`o_unsync_cnt` |
| `本層邏輯` | `o_*（輸出）` | o_* | `o_tlast` |

</details>

<details markdown="1"><summary>埠（25）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_pkt_len` | 輸入 | `[W_CNT-1:0]` |
| `i_pkt_len_en` | 輸入 | 1 |
| `i_gnt_idx` | 輸入 | `[W_INPT-1:0]` |
| `o_tlast` | 輸出 | `[N_INPT-1:0]` |
| `i_tlast_done` | 輸入 | 1 |
| `o_unsync` | 輸出 | 1 |
| `o_unsync_cnt` | 輸出 | `[W_CNT-1:0]` |
| `i_crc` | 輸入 | `[31:0]` |
| `o_crc` | 輸出 | `[31:0]` |
| `o_crc_idx` | 輸出 | `[$clog2(N_INPT):0]` |
| `o_crc_valid` | 輸出 | 1 |
| `i_axis_tvalid` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tlast` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tdata` | 輸入 | `[W_DATA-1:0]` |
| `i_axis_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `i_axis_tuser` | 輸入 | `[N_INPT-1:0]` |
| `o_axis_tready` | 輸出 | `[N_INPT-1:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[W_DATA-1:0]` |
| `o_axis_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `i_axis_tready` | 輸入 | 1 |
| `o_hif_not_busy_soon` | 輸出 | 1 |

</details>

被誰使用：[`dp_pkt_top`](README.md)（`dp_data_inst`）
