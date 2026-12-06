# `streaming_cdc`

位置：[`HOLOLINK_top`](../README.md) › **`streaming_cdc`**（`u_ptp_hif_cdc`）

## 功能綜觀

持續變化的多位元值（例如 PTP 時間）的跨時脈：來源端把值寫入雙時脈 FIFO，目的端連續讀出；來源較快時以相位累加器限制寫入速率。

原始碼：[`fpga/nv_hsb_ip/misc/streaming_cdc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv)（152 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![streaming_cdc block view](streaming_cdc.svg)](streaming_cdc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_dst_ready_sync` | [`data_sync`](data_sync.md) | 把目的端可接收（`dst_ready`）同步到來源時脈。 |
| `u_dc_fifo_stub` | [`dc_fifo_stub`](dc_fifo_stub.md) | 雙時脈 FIFO：來源時脈寫入每筆資料，目的時脈讀出並輸出 `o_dst_data` / `o_dst_valid`。 |
| 本層邏輯「本層邏輯」 | — | 固定速率的跨時脈串流：來源端在目的端就緒（`dst_ready` 經 `u_dst_ready_sync` 同步）且 FIFO 未接近滿時寫… |

### `u_dst_ready_sync`（data_sync）

把目的端可接收（`dst_ready`）同步到來源時脈。

- 輸入來自：本層邏輯「本層邏輯」（dst_ready）
- 輸出送往：本層邏輯「本層邏輯」（dst_ready_sync）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`、`RST_SYNC = "TRUE"`
- 原始碼：[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L98-L103)

### `u_dc_fifo_stub`（dc_fifo_stub）

雙時脈 FIFO：來源時脈寫入每筆資料，目的時脈讀出並輸出 `o_dst_data` / `o_dst_valid`。

- 輸入來自：本模組的輸入埠（i_src_data）；本層邏輯「本層邏輯」（src_valid）
- 輸出送往：本層邏輯「本層邏輯」（fifo_aempty 等 3 條）；本模組的輸出埠（o_dst_data、o_dst_valid）
- 參數：`ALMOST_FULL = 7`、`FIFO_DEPTH = 16`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L118-L122)

### 本層邏輯「本層邏輯」

固定速率的跨時脈串流：來源端在目的端就緒（`dst_ready` 經 `u_dst_ready_sync` 同步）且 FIFO 未接近滿時寫入。有 `PHASE_INCREMENT` 設定時用相位累加器控制寫入速率：每拍加上增量，進位時才產生一次 `src_valid`。目的端只要 FIFO 不空就讀（`fifo_rd_en = !fifo_empty`）。

- 輸入來自：`u_dst_ready_sync`（dst_ready_sync）；`u_dc_fifo_stub`（fifo_aempty 等 3 條）
- 輸出送往：`u_dst_ready_sync`（dst_ready）；`u_dc_fifo_stub`（src_valid）
- 詳細說明：[本層邏輯](streaming_cdc-logic.md)

## 運作細節

| 部分 | 行為 |
|---|---|
| FIFO | `dc_fifo_stub`，深度 16、almost full 7；目的端只要非空就讀 |
| 來源較慢（`SRC_FREQ ≤ DST_FREQ`） | 每個來源時脈都寫一筆 |
| 來源較快 | 8-bit 相位累加器把寫入速率壓到目的端頻率的 99 % 以下，例如 PTP 100.45 MHz → APB 19.53 MHz：`PHASE_INCREMENT = 49`，寫入速率 = 49/256 × 100.45 ≈ 19.23 MHz |
| 起動 | 目的端離開 reset 後的 `dst_ready` 同步回來源端才開始寫 |

因為寫入速率永遠不超過讀出速率，FIFO 幾乎保持空的。一筆值從寫入到出現在 `o_dst_data` 的路徑：來源端寫入同一拍更新 `wr_gray` → 目的端兩級同步（`SYNC_DEPTH = 2`）→ `rdcount_nxt` 不為 0，下一拍 `empty` 清除（[dc_fifo_generic.sv#L296–L302](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L296-L302)）→ `fifo_rd_en = !fifo_empty`（[streaming_cdc.sv#L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L142)）→ 下一拍 `dout` 與 `dval`。共 3 個完整目的端時脈，加上寫入到第一個目的端邊緣的 0–1 個時脈，也就是 **3–4 個目的端時脈**；此外 `o_dst_data` 在兩次更新之間保持不變，來源較慢時最多再舊 1 個來源時脈（來源較快、經相位累加器降速時最多再舊 ⌈256 / `PHASE_INCREMENT`⌉ 個來源時脈）。

| 板級 | 目的端（HIF） | CDC 固定延遲 | 加上取樣保持（PTP 時脈） |
|---|---|---|---|
| CPNX100 / NV MIPI | 156.25 MHz | 19.2–25.6 ns | 19.2–35.6 ns |
| MPF200 | 156.25 MHz | 19.2–25.6 ns | 19.2–35.2 ns |
| PYNQ RFSoC | 322.27 MHz | 9.3–12.4 ns | 9.3–22.4 ns |
| Terasic S10 | 201.42 MHz | 14.9–19.9 ns | 14.9–29.8 ns |

RTL 沒有補償這段延遲；`dp_pkt_top` 的 metadata 與 CoE 時間戳都取自這個值。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `DST_FREQ` / `SRC_FREQ`

| 條件 | RTL 行為 |
|---|---|
| `SRC_FREQ <= DST_FREQ` | 目的端不慢於來源端：只要目的端 ready（已同步）且 FIFO 未 almost-full，`src_valid` 每拍為 1。 |
| `SRC_FREQ > DST_FREQ` | 來源端較快：以相位累加器 `phase_accumulator + PHASE_INCREMENT` 的進位作為 `src_valid`，限制寫入速率不超過目的端；不 ready 時累加器清 0。 |

只有宣告、assign 或 always 的分支：

- `SRC_FREQ <= DST_FREQ`：[L54–L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L54-L64)
- 以上條件都不成立（`else`）：[L65–L82](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L65-L82)

設定值：

- `DST_FREQ` 預設 `100000000`
- `HOLOLINK_top` 的 `u_ptp_hif_cdc` 傳入 ``HIF_CLK_FREQ`
- `HOLOLINK_top` 的 `u_ptp_apb_cdc` 傳入 ``APB_CLK_FREQ`
- `SRC_FREQ` 預設 `100000000`
- `HOLOLINK_top` 的 `u_ptp_hif_cdc` 傳入 ``PTP_CLK_FREQ`
- `HOLOLINK_top` 的 `u_ptp_apb_cdc` 傳入 ``PTP_CLK_FREQ`

## 參考

<details markdown="1"><summary>參數（3）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `64` |  |
| `SRC_FREQ` | `100000000` |  |
| `DST_FREQ` | `100000000` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_ptp_hif_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1012) | `DATA_WIDTH = 80`、`SRC_FREQ = `PTP_CLK_FREQ`、`DST_FREQ = `HIF_CLK_FREQ` |
| [`HOLOLINK_top`](../README.md) | [`u_ptp_apb_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1026) | `DATA_WIDTH = 80`、`SRC_FREQ = `PTP_CLK_FREQ`、`DST_FREQ = `APB_CLK_FREQ` |

</details>

<details markdown="1"><summary>連線明細（6）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_dst_ready_sync` | `本層邏輯` | dst_ready_sync | `dst_ready_sync` |
| `u_dc_fifo_stub` | `本層邏輯` | fifo_aempty 等 3 條 | `fifo_aempty`、`fifo_afull`、`fifo_empty` |
| `其他（輸入）` | `u_dc_fifo_stub` | i_src_data | `i_src_data` |
| `u_dc_fifo_stub` | `其他（輸出）` | o_dst_data、o_dst_valid | `o_dst_data`、`o_dst_valid` |
| `本層邏輯` | `u_dst_ready_sync` | dst_ready | `dst_ready` |
| `本層邏輯` | `u_dc_fifo_stub` | src_valid | `src_valid` |

</details>

<details markdown="1"><summary>埠（7）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_src_clk` | 輸入 | 1 |
| `i_dst_clk` | 輸入 | 1 |
| `i_src_rst` | 輸入 | 1 |
| `i_dst_rst` | 輸入 | 1 |
| `i_src_data` | 輸入 | `[DATA_WIDTH-1:0]` |
| `o_dst_data` | 輸出 | `[DATA_WIDTH-1:0]` |
| `o_dst_valid` | 輸出 | 1 |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`u_ptp_hif_cdc`、`u_ptp_apb_cdc`）
