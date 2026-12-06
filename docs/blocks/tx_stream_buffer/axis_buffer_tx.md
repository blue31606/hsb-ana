# `axis_buffer_tx`

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › **`axis_buffer_tx`**（`u_axis_tx_buffer`）

原始碼：[`fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv)（373 行）。分類：緩衝・記憶體。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_buffer_tx block view](axis_buffer_tx.svg)](axis_buffer_tx.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](axis_buffer_tx-logic.md) | TX 方向的封包緩衝控制（與 axis_buffer 類似但較簡化）。 |

## 運作

TX 方向的封包緩衝控制（與 axis_buffer 類似但較簡化）。(1) `gbx_axis_tkcnt` 把 `tkeep` 壓成最後有效 byte 的索引存進 FIFO，讀出時 `reg_axis_tkeep` 還原。(2) 寫入端每寫完一個封包（FIFO 寫入的最後一拍）送一個 `in_pkt_done` 脈衝到讀出端；讀出端以 `pkt_cnt` 記錄 FIFO 中的完整封包數（收到加一、送完減一）。(3) `WAIT2SEND` 模式下只有 `pkt_cnt` 大於 0（或這拍剛收到一包）時 `clear_to_send` 才成立；不啟用時永遠可送。`cdc_tvalid_hold` 在下游沒接受時把 `tvalid` 保持到下一拍。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `IN_DWIDTH` | `64` |  |
| `OUT_DWIDTH` | `8` |  |
| `BUF_DEPTH` | `256` |  |
| `DUAL_CLOCK` | `0` |  |
| `W_USER` | `1` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `DUAL_CLOCK`

`1` 時 FIFO 用 `dc_fifo_stub`（雙時脈），`0` 時用 `sc_fifo`（單時脈）。`tx_stream_buffer` 傳入 `DUAL_CLOCK = 1`。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `DUAL_CLOCK == 1` | `axis_buffer_cdc`（dc_fifo_stub） | [L157–L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L157-L185) |
| `DUAL_CLOCK == 0` | `axis_buffer_sc`（sc_fifo） | [L186–L212](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L186-L212) |

設定值：

- `DUAL_CLOCK` 預設 `0`
- `tx_stream_buffer` 的 `u_axis_tx_buffer` 傳入 `1`

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`tx_stream_buffer`](README.md) | [`u_axis_tx_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L156) | `IN_DWIDTH = HOST_DWIDTH`、`OUT_DWIDTH = SENSOR_DWIDTH`、`BUF_DEPTH = FIFO_DEPTH`、`DUAL_CLOCK = 1` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_axis_in_gearbox` | [`axis_gearbox`](../lib/axis_gearbox.md) |  | [L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L104-L108) |
| `axis_buffer_cdc` | [`dc_fifo_stub`](../lib/dc_fifo_stub.md) | if（DUAL_CLOCK == 1） | [L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L158-L164) |
| `axis_buffer_sc` | [`sc_fifo`](../lib/sc_fifo.md) | if（DUAL_CLOCK == 0） | [L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L187-L193) |
| `u_pkt_cnt_sync` | [`pulse_sync`](../lib/pulse_sync.md) |  | [L280](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L280) |
| `u_axis_reg` | [`axis_reg`](../lib/axis_reg.md) |  | [L310](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L310-L313) |
| `u_axis_out_gearbox` | [`axis_gearbox`](../lib/axis_gearbox.md) |  | [L333](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L333-L337) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_buffer_cdc` | `其他（輸出）` | o_buffer_aempty 等 8 條 | `o_buffer_aempty`、`o_buffer_afull`、`o_buffer_empty`、`o_buffer_full`、`o_buffer_over`、`o_buffer_rdcnt`、`o_buffer_under`、`o_buffer_wrcnt` |
| `axis_buffer_sc` | `其他（輸出）` | o_buffer_aempty 等 8 條 | `o_buffer_aempty`、`o_buffer_afull`、`o_buffer_empty`、`o_buffer_full`、`o_buffer_over`、`o_buffer_rdcnt`、`o_buffer_under`、`o_buffer_wrcnt` |
| `axis_buffer_cdc` | `u_axis_reg` | cdc_axis_tdata 等 5 條 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_sc` | `u_axis_reg` | cdc_axis_tdata 等 5 條 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_cdc` | `axis_buffer_sc` | fifo_rden | `fifo_rden` |
| `axis_buffer_sc` | `axis_buffer_cdc` | fifo_rden | `fifo_rden` |
| `u_axis_in_gearbox` | `axis_buffer_cdc` | fifo_din、fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `axis_buffer_sc` | fifo_din、fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `本層邏輯` | gbx_axis_* | `gbx_axis_tkeep` |
| `i_axis_rx_*（輸入）` | `u_axis_in_gearbox` | i_axis_rx_* | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `u_pkt_cnt_sync` | `本層邏輯` | in_pkt_done_sync | `in_pkt_done_sync` |
| `u_axis_out_gearbox` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `u_axis_reg` | `u_axis_out_gearbox` | reg_axis_* | `reg_axis_tdata`、`reg_axis_tlast`、`reg_axis_tuser`、`reg_axis_tvalid` |
| `u_axis_reg` | `本層邏輯` | reg_axis_tkcnt_* | `reg_axis_tkcnt` |
| `本層邏輯` | `u_pkt_cnt_sync` | in_pkt_done | `in_pkt_done` |
| `本層邏輯` | `u_axis_out_gearbox` | reg_axis_* | `reg_axis_tkeep` |

</details>

## 埠

<details><summary>24 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `in_clk` | 輸入 | 1 |
| `in_rst` | 輸入 | 1 |
| `out_clk` | 輸入 | 1 |
| `out_rst` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[IN_DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_rx_tkeep` | 輸入 | `[(IN_DWIDTH/8)-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[OUT_DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[(OUT_DWIDTH/8)-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |
| `o_buffer_afull` | 輸出 | 1 |
| `o_buffer_aempty` | 輸出 | 1 |
| `o_buffer_full` | 輸出 | 1 |
| `o_buffer_empty` | 輸出 | 1 |
| `o_buffer_wrcnt` | 輸出 | `[FIFO_DEPTH_W-1:0]` |
| `o_buffer_rdcnt` | 輸出 | `[FIFO_DEPTH_W-1:0]` |
| `o_buffer_over` | 輸出 | 1 |
| `o_buffer_under` | 輸出 | 1 |

</details>

## 被誰使用

- [`tx_stream_buffer`](README.md)：`u_axis_tx_buffer`
