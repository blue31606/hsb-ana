# `streaming_cdc`

位置：[`HOLOLINK_top`](../README.md) › **`streaming_cdc`**（`u_ptp_hif_cdc`）

原始碼：[`fpga/nv_hsb_ip/misc/streaming_cdc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv)（152 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![streaming_cdc block view](streaming_cdc.svg)](streaming_cdc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](streaming_cdc-logic.md) | 固定速率的跨時脈串流：來源端在目的端就緒（`dst_ready` 經 `u_dst_ready_sync` 同步）且 FIFO 未接近滿時寫… |

## 說明

[streaming_cdc.sv#L16–L144](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L16-L144)：給持續變化的值（PTP 時間）用。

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

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `64` |  |
| `SRC_FREQ` | `100000000` |  |
| `DST_FREQ` | `100000000` |  |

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

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_ptp_hif_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1012) | `DATA_WIDTH = 80`、`SRC_FREQ = `PTP_CLK_FREQ`、`DST_FREQ = `HIF_CLK_FREQ` |
| [`HOLOLINK_top`](../README.md) | [`u_ptp_apb_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1026) | `DATA_WIDTH = 80`、`SRC_FREQ = `PTP_CLK_FREQ`、`DST_FREQ = `APB_CLK_FREQ` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_dst_ready_sync` | [`data_sync`](data_sync.md) |  | [L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L98-L103) |
| `u_dc_fifo_stub` | [`dc_fifo_stub`](dc_fifo_stub.md) |  | [L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L118-L122) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_dst_ready_sync` | `本層邏輯` | dst_ready_sync | `dst_ready_sync` |
| `u_dc_fifo_stub` | `本層邏輯` | fifo_aempty 等 3 條 | `fifo_aempty`、`fifo_afull`、`fifo_empty` |
| `其他（輸入）` | `u_dc_fifo_stub` | i_src_data | `i_src_data` |
| `u_dc_fifo_stub` | `其他（輸出）` | o_dst_data、o_dst_valid | `o_dst_data`、`o_dst_valid` |
| `本層邏輯` | `u_dst_ready_sync` | dst_ready | `dst_ready` |
| `本層邏輯` | `u_dc_fifo_stub` | src_valid | `src_valid` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_src_clk` | 輸入 | 1 |
| `i_dst_clk` | 輸入 | 1 |
| `i_src_rst` | 輸入 | 1 |
| `i_dst_rst` | 輸入 | 1 |
| `i_src_data` | 輸入 | `[DATA_WIDTH-1:0]` |
| `o_dst_data` | 輸出 | `[DATA_WIDTH-1:0]` |
| `o_dst_valid` | 輸出 | 1 |

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_ptp_hif_cdc`、`u_ptp_apb_cdc`
