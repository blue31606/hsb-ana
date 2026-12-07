# `dc_fifo_stub`

位置：[`HOLOLINK_top`](../README.md) › [`streaming_cdc`](streaming_cdc.md) › **`dc_fifo_stub`**（`u_dc_fifo_stub`）

## 功能綜觀

雙時脈 FIFO 的轉接層：把參數與埠直接轉給 `dc_fifo_generic`。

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

## 運作機制

`dc_fifo_generic` 的包裝：把埠名改成 `wren` / `wrdin` / `rden` / `rddout` 等，並把非同步 reset `rst` 固定為 0（只用兩端各自的同步 reset）。模擬時加上溢位 / 讀空的 assertion。被 `axis_buffer`、`axis_buffer_tx`、`streaming_cdc` 用作跨時脈 FIFO；指標與旗標的運作見 [`dc_fifo_generic`](../lib/dc_fifo_generic.md)。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

只改變本模組自己邏輯的條件：定義了 `ASSERT_ON`。

設定值：

- `ASSERT_ON`：各板級都未定義

## 相關

被誰使用：[`axis_buffer`](axis_buffer.md)（`axis_buffer_cdc`、`latency_buffer`）；[`streaming_cdc`](streaming_cdc.md)（`u_dc_fifo_stub`）；[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`axis_buffer_cdc`）
