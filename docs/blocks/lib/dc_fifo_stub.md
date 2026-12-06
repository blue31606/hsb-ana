# `dc_fifo_stub`

位置：[`HOLOLINK_top`](../README.md) › [`streaming_cdc`](streaming_cdc.md) › **`dc_fifo_stub`**（`u_dc_fifo_stub`）

## 功能綜觀

雙時脈 FIFO 的轉接層：把參數與埠直接轉給 `dc_fifo_generic`。

原始碼：[`fpga/nv_hsb_ip/misc/dc_fifo_stub.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv)（89 行）。分類：資料路徑・緩衝。

## 方塊圖

[![dc_fifo_stub block view](dc_fifo_stub.svg)](dc_fifo_stub.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_dc_fifo` | [`dc_fifo_generic`](dc_fifo_generic.md) | 實際的雙時脈 FIFO 實作 |

### `u_dc_fifo`（dc_fifo_generic）

實際的雙時脈 FIFO 實作；`dc_fifo_stub` 只是把參數與埠轉接過去。

- 輸入來自：本模組的輸入埠（rden 等 3 條）
- 輸出送往：本模組的輸出埠（aempty 等 10 條）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L52](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv#L52-L58)

## 運作細節

`dc_fifo_generic` 的包裝：把埠名改成 `wren` / `wrdin` / `rden` / `rddout` 等，並把非同步 reset `rst` 固定為 0（只用兩端各自的同步 reset）。模擬時加上溢位 / 讀空的 assertion。被 `axis_buffer`、`axis_buffer_tx`、`streaming_cdc` 用作跨時脈 FIFO；指標與旗標的運作見 [`dc_fifo_generic`](../lib/dc_fifo_generic.md)。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `ASSERT_ON`：[L79–L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv#L79-L86)

設定值：

- `ASSERT_ON`：各板級都未定義

## 參考

<details markdown="1"><summary>參數（5）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `8` |  |
| `FIFO_DEPTH` | `512` |  |
| `ALMOST_FULL` | `FIFO_DEPTH-4` |  |
| `ALMOST_EMPTY` | `4` |  |
| `MEM_STYLE` | `"LUT"` | "LUT"\|"BLOCK" |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`axis_buffer`](axis_buffer.md) | [`axis_buffer_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L149) | `DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = "BLOCK"` |
| [`axis_buffer`](axis_buffer.md) | [`latency_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L393) | `DATA_WIDTH = LATENCY_CNT_WIDTH`、`FIFO_DEPTH = 8` |
| [`streaming_cdc`](streaming_cdc.md) | [`u_dc_fifo_stub`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L122) | `DATA_WIDTH = DATA_WIDTH`、`ALMOST_FULL = 7`、`FIFO_DEPTH = 16` |
| [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md) | [`axis_buffer_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L164) | `DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = "BLOCK"` |

</details>

<details markdown="1"><summary>連線明細（2）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_dc_fifo` | `其他（輸出）` | aempty 等 10 條 | `aempty`、`afull`、`empty`、`full`、`over`、`rdcount`、`rddout`、`rdval` …（共 10） |
| `其他（輸入）` | `u_dc_fifo` | rden 等 3 條 | `rden`、`wrdin`、`wren` |

</details>

<details markdown="1"><summary>埠（17）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `wrclk` | 輸入 | 1 |
| `wrrst` | 輸入 | 1 |
| `wren` | 輸入 | 1 |
| `wrdin` | 輸入 | `[DATA_WIDTH-1:0]` |
| `wrcount` | 輸出 | `[ADDR_WIDTH-1:0]` |
| `full` | 輸出 | 1 |
| `afull` | 輸出 | 1 |
| `over` | 輸出 | 1 |
| `rdclk` | 輸入 | 1 |
| `rdrst` | 輸入 | 1 |
| `rden` | 輸入 | 1 |
| `rddout` | 輸出 | `[DATA_WIDTH-1:0]` |
| `rdval` | 輸出 | 1 |
| `rdcount` | 輸出 | `[ADDR_WIDTH-1:0]` |
| `empty` | 輸出 | 1 |
| `aempty` | 輸出 | 1 |
| `under` | 輸出 | 1 |

</details>

被誰使用：[`axis_buffer`](axis_buffer.md)（`axis_buffer_cdc`、`latency_buffer`）；[`streaming_cdc`](streaming_cdc.md)（`u_dc_fifo_stub`）；[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`axis_buffer_cdc`）
