# `dc_fifo_generic`

位置：[`HOLOLINK_top`](../README.md) › [`streaming_cdc`](streaming_cdc.md) › [`dc_fifo_stub`](dc_fifo_stub.md) › **`dc_fifo_generic`**（`u_dc_fifo`）

原始碼：[`fpga/nv_hsb_ip/misc/dc_fifo_generic.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv)（399 行）。分類：緩衝・記憶體。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![dc_fifo_generic block view](dc_fifo_generic.svg)](dc_fifo_generic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](dc_fifo_generic-logic.md) | 雙時脈 FIFO 的指標與旗標邏輯。 |

## 說明

[dc_fifo_generic.sv#L55–L398](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L55-L398)：

| 項目 | 行為 |
|---|---|
| 指標 | 二進位計數器 + Gray code（`(bin >> 1) ^ bin`），位址比深度多 1 bit 區分滿 / 空 |
| 跨時脈 | Gray 指標經 `data_sync` 2 級同步，再轉回二進位算數量；每次寫或讀只變 1 bit，所以多 bit 同步是安全的 |
| 實體深度 | `2^⌈log2(FIFO_DEPTH)⌉`：例如 VP FIFO 的 `FIFO_DEPTH = 1006` 實際是 1024 筆 |
| 旗標 | `full` / `afull` 在寫端、`empty` / `aempty` 在讀端計算；用同步後（較舊）的對方指標，所以偏保守 |
| 溢位 / 下溢 | `wr & full` 時不寫、`over` 拉高；`rd & empty` 時不讀、`under` 拉高。`dc_fifo_stub` 在 `ASSERT_ON` 時對兩者下 assertion |
| reset | 兩端都要 reset。`cdc_reset_handshake` 完成前，寫端不寫、讀端 `empty` 保持 1 |
| RAM | `MEM_STYLE`：LUT、BLOCK 或 AUTO。AUTO 的判斷前後不一致：分散式用 `BUF_DEPTH < 128`、block 用 `FIFO_DEPTH ≥ 128`，`FIFO_DEPTH` 在 65–127 之間時兩者都不成立，交給合成工具自行推斷（[dc_fifo_generic.sv#L357–L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L357-L370)） |

`dc_fifo_stub` 是包裝層，註解說明可替換為廠商原生 FIFO；替換後實體深度與旗標時序可能不同。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `16` |  |
| `FIFO_DEPTH` | `512` |  |
| `ALMOST_FULL` | `FIFO_DEPTH-4` |  |
| `ALMOST_EMPTY` | `4` |  |
| `SYNC_DEPTH` | `2` |  |
| `RST_SYNC` | `#quot; #quot;` | #quot;TRUE#quot;#124;#quot;FALSE#quot; |
| `MEM_STYLE` | `#quot; #quot;` | #quot;LUT#quot;#124;#quot;BLOCK#quot; |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dc_fifo_stub`](dc_fifo_stub.md) | [`u_dc_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv#L58) | `DATA_WIDTH = DATA_WIDTH`、`FIFO_DEPTH = FIFO_DEPTH`、`ALMOST_FULL = ALMOST_FULL`、`ALMOST_EMPTY = ALMOST_EMPTY`、`MEM_STYLE = MEM_STYLE` |

## 注意事項

### NT-12

**註**｜`dc_fifo` AUTO RAM 判斷條件前後不一致

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_cdc_reset_handshake` | [`cdc_reset_handshake`](cdc_reset_handshake.md) | if（RST_SYNC == " "） | [L74](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L74) |
| `rd_ptr_sync_inst` | [`data_sync`](data_sync.md) | if（RST_SYNC == " "） | [L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L209-L213) |
| `wr_ptr_sync_inst` | [`data_sync`](data_sync.md) | if（RST_SYNC == " "） | [L220](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L220-L224) |
| `rd_ptr_sync_inst` | [`data_sync`](data_sync.md) | else | [L232](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L232-L236) |
| `wr_ptr_sync_inst` | [`data_sync`](data_sync.md) | else | [L243](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L243-L247) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | din | `din` |
| `其他（輸入）` | `其他（輸出）` | over、under | `over`、`under` |
| `rd_ptr_sync_inst` | `本層邏輯` | rd_gray_wrsync | `rd_gray_wrsync` |
| `rd_ptr_sync_inst` | `本層邏輯` | rd_gray_wrsync | `rd_gray_wrsync` |
| `u_cdc_reset_handshake` | `本層邏輯` | rd_init_done、wr_init_done | `rd_init_done`、`wr_init_done` |
| `wr_ptr_sync_inst` | `本層邏輯` | wr_gray_rdsync | `wr_gray_rdsync` |
| `wr_ptr_sync_inst` | `本層邏輯` | wr_gray_rdsync | `wr_gray_rdsync` |
| `本層邏輯` | `其他（輸出）` | aempty 等 8 條 | `aempty`、`afull`、`dout`、`dval`、`empty`、`full`、`rdcount`、`wrcount` |
| `本層邏輯` | `rd_ptr_sync_inst` | rd_gray | `rd_gray` |
| `本層邏輯` | `rd_ptr_sync_inst` | rd_gray | `rd_gray` |
| `本層邏輯` | `wr_ptr_sync_inst` | wr_gray | `wr_gray` |
| `本層邏輯` | `wr_ptr_sync_inst` | wr_gray | `wr_gray` |

</details>

## 埠

<details><summary>18 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `rst` | 輸入 | 1 |
| `wrclk` | 輸入 | 1 |
| `wrrst` | 輸入 | 1 |
| `wr` | 輸入 | 1 |
| `din` | 輸入 | `[DATA_WIDTH-1:0]` |
| `wrcount` | 輸出 | `[ADDR_WIDTH-1:0]` |
| `full` | 輸出 | 1 |
| `afull` | 輸出 | 1 |
| `over` | 輸出 | 1 |
| `rdclk` | 輸入 | 1 |
| `rdrst` | 輸入 | 1 |
| `rd` | 輸入 | 1 |
| `dout` | 輸出 | `[DATA_WIDTH-1:0]` |
| `dval` | 輸出 | 1 |
| `rdcount` | 輸出 | `[ADDR_WIDTH-1:0]` |
| `empty` | 輸出 | 1 |
| `aempty` | 輸出 | 1 |
| `under` | 輸出 | 1 |

</details>

## 被誰使用

- [`dc_fifo_stub`](dc_fifo_stub.md)：`u_dc_fifo`
