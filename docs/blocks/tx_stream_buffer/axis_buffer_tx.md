# `axis_buffer_tx`

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › **`axis_buffer_tx`**（`u_axis_tx_buffer`）

## 功能綜觀

TX 方向的封包緩衝（`tx_stream_buffer` 使用），結構與 `axis_buffer` 類似：寬度轉換 → FIFO → 暫存 → 寬度轉換，並輸出 FIFO 水位給上層做預填與 PAUSE 判斷。

原始碼：[`fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv)（373 行）。分類：資料路徑・緩衝。

## 方塊圖

[![axis_buffer_tx block view](axis_buffer_tx.svg)](axis_buffer_tx.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_in_gearbox` | [`axis_gearbox`](../lib/axis_gearbox.md) | 輸入端的寬度轉換。 |
| `axis_buffer_cdc` | [`dc_fifo_stub`](../lib/dc_fifo_stub.md) | `DUAL_CLOCK = 1` 時的資料 FIFO（雙時脈），並輸出水位與計數。 |
| `axis_buffer_sc` | [`sc_fifo`](../lib/sc_fifo.md) | `DUAL_CLOCK = 0` 時的資料 FIFO（單時脈）。 |
| `u_pkt_cnt_sync` | [`pulse_sync`](../lib/pulse_sync.md) | 寫入端每收完一個封包產生脈衝，同步到讀出端計數。 |
| `u_axis_reg` | [`axis_reg`](../lib/axis_reg.md) | FIFO 讀出端的暫存級。 |
| `u_axis_out_gearbox` | [`axis_gearbox`](../lib/axis_gearbox.md) | 輸出端的寬度轉換。 |
| 本層邏輯「本層邏輯」 | — | TX 方向的封包緩衝控制（與 axis_buffer 類似但較簡化）。 |

### `u_axis_in_gearbox`（axis_gearbox）

輸入端的寬度轉換。

- 輸入來自：埠 `i_axis_rx_*`（i_axis_rx_*）
- 輸出送往：`axis_buffer_cdc`（fifo_din、fifo_wren）；`axis_buffer_sc`（fifo_din、fifo_wren）；本層邏輯「本層邏輯」（gbx_axis_*）
- 參數：`DIN_WIDTH = IN_DWIDTH`、`DOUT_WIDTH = CENTER_WIDTH`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L104-L108)

### `axis_buffer_cdc`（dc_fifo_stub）

`DUAL_CLOCK = 1` 時的資料 FIFO（雙時脈），並輸出水位與計數。

- 輸入來自：`axis_buffer_sc`（fifo_rden）；`u_axis_in_gearbox`（fifo_din、fifo_wren）
- 輸出送往：本模組的輸出埠（o_buffer_aempty 等 8 條）；`u_axis_reg`（cdc_axis_tdata 等 5 條）；`axis_buffer_sc`（fifo_rden）
- 參數：`DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = "BLOCK"`
- 所在區塊：if（DUAL_CLOCK == 1）
- 原始碼：[L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L158-L164)

### `axis_buffer_sc`（sc_fifo）

`DUAL_CLOCK = 0` 時的資料 FIFO（單時脈）。

- 輸入來自：`axis_buffer_cdc`（fifo_rden）；`u_axis_in_gearbox`（fifo_din、fifo_wren）
- 輸出送往：本模組的輸出埠（o_buffer_aempty 等 8 條）；`u_axis_reg`（cdc_axis_tdata 等 5 條）；`axis_buffer_cdc`（fifo_rden）
- 參數：`DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = "BLOCK"`
- 所在區塊：if（DUAL_CLOCK == 0）
- 原始碼：[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L187-L193)

### `u_pkt_cnt_sync`（pulse_sync）

寫入端每收完一個封包產生脈衝，同步到讀出端計數。

- 輸入來自：本層邏輯「本層邏輯」（in_pkt_done）
- 輸出送往：本層邏輯「本層邏輯」（in_pkt_done_sync）
- 原始碼：[L280](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L280)

### `u_axis_reg`（axis_reg）

FIFO 讀出端的暫存級。

- 輸入來自：`axis_buffer_cdc`（cdc_axis_tdata 等 5 條）；`axis_buffer_sc`（cdc_axis_tdata 等 5 條）
- 輸出送往：`u_axis_out_gearbox`（reg_axis_*）；本層邏輯「本層邏輯」（reg_axis_tkcnt_*）
- 參數：`DWIDTH = CENTER_WIDTH + CENTER_KEEP_CNT_WIDTH + W_USER + 1`、`SKID = 1`
- 原始碼：[L310](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L310-L313)

### `u_axis_out_gearbox`（axis_gearbox）

輸出端的寬度轉換。

- 輸入來自：`u_axis_reg`（reg_axis_*）；本層邏輯「本層邏輯」（reg_axis_*）
- 輸出送往：埠 `o_axis_tx_*`（o_axis_tx_*）
- 參數：`DIN_WIDTH = CENTER_WIDTH`、`DOUT_WIDTH = OUT_DWIDTH`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L333](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L333-L337)

### 本層邏輯「本層邏輯」

TX 方向的封包緩衝控制（與 axis_buffer 類似但較簡化）。(1) `gbx_axis_tkcnt` 把 `tkeep` 壓成最後有效 byte 的索引存進 FIFO，讀出時 `reg_axis_tkeep` 還原。(2) 寫入端每寫完一個封包（FIFO 寫入的最後一拍）送一個 `in_pkt_done` 脈衝到讀出端；讀出端以 `pkt_cnt` 記錄 FIFO 中的完整封包數（收到加一、送完減一）。(3) `WAIT2SEND` 模式下只有 `pkt_cnt` 大於 0（或這拍剛收到一包）時 `clear_to_send` 才成立；不啟用時永遠可送。`cdc_tvalid_hold` 在下游沒接受時把 `tvalid` 保持到下一拍。

- 輸入來自：`u_axis_in_gearbox`（gbx_axis_*）；`u_pkt_cnt_sync`（in_pkt_done_sync）；`u_axis_reg`（reg_axis_tkcnt_*）
- 輸出送往：`u_pkt_cnt_sync`（in_pkt_done）；`u_axis_out_gearbox`（reg_axis_*）
- 詳細說明：[本層邏輯](axis_buffer_tx-logic.md)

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

## 參考

<details markdown="1"><summary>參數（5）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `IN_DWIDTH` | `64` |  |
| `OUT_DWIDTH` | `8` |  |
| `BUF_DEPTH` | `256` |  |
| `DUAL_CLOCK` | `0` |  |
| `W_USER` | `1` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`tx_stream_buffer`](README.md) | [`u_axis_tx_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L156) | `IN_DWIDTH = HOST_DWIDTH`、`OUT_DWIDTH = SENSOR_DWIDTH`、`BUF_DEPTH = FIFO_DEPTH`、`DUAL_CLOCK = 1` |

</details>

<details markdown="1"><summary>連線明細（16）</summary>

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

<details markdown="1"><summary>埠（24）</summary>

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

被誰使用：[`tx_stream_buffer`](README.md)（`u_axis_tx_buffer`）
