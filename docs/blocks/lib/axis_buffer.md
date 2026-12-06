# `axis_buffer`

位置：[`HOLOLINK_top`](../README.md) › **`axis_buffer`**（`u_axis_sif_rx_buffer`）

## 功能綜觀

通用的 AXIS 封包緩衝：輸入端寬度轉換 → FIFO（單時脈或雙時脈）→ 輸出暫存 → 輸出端寬度轉換。可選擇存滿整包才送（`WAIT2SEND`）、封包間延遲（`LATENCY_CNT`）、無背壓模式。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_buffer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv)（535 行）。分類：緩衝・記憶體。

## 方塊圖

[![axis_buffer block view](axis_buffer.svg)](axis_buffer.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_in_gearbox` | [`axis_gearbox`](axis_gearbox.md) | 輸入端的寬度轉換：`IN_DWIDTH` 轉成 FIFO 的寬度。 |
| `axis_buffer_cdc` | [`dc_fifo_stub`](dc_fifo_stub.md) | `DUAL_CLOCK = 1` 時的資料 FIFO：輸入時脈寫、輸出時脈讀。 |
| `axis_buffer_sc` | [`sc_fifo`](sc_fifo.md) | `DUAL_CLOCK = 0` 時的資料 FIFO：單一時脈。 |
| `u_pkt_cnt_sync` | [`data_sync`](data_sync.md) | `WAIT2SEND` 且雙時脈時，把寫入端的封包計數（Gray code）同步到讀出端，用來判斷 FIFO 內是否有完整封包。 |
| `latency_buffer` | [`dc_fifo_stub`](dc_fifo_stub.md) | `LATENCY_CNT > 0` 時存每個封包的延遲偏移 |
| `u_latency_cdc` | [`reg_cdc`](reg_cdc.md) | 把延遲計數從輸出時脈送回輸入時脈。 |
| `latency_buffer` | [`sc_fifo`](sc_fifo.md) | `LATENCY_CNT > 0` 時存每個封包的延遲偏移 |
| `u_axis_reg` | [`axis_reg`](axis_reg.md) | FIFO 讀出端的暫存級（可設定是否有 skid buffer）。 |
| `u_axis_out_gearbox` | [`axis_gearbox`](axis_gearbox.md) | 輸出端的寬度轉換：FIFO 寬度轉成 `OUT_DWIDTH`。 |
| 本層邏輯「本層邏輯」 | — | 這段是 axis_buffer 的封包計數與延遲控制。 |

### `u_axis_in_gearbox`（axis_gearbox）

輸入端的寬度轉換：`IN_DWIDTH` 轉成 FIFO 的寬度。

- 輸入來自：埠 `i_axis_rx_*`（i_axis_rx_*）
- 輸出送往：`axis_buffer_cdc`（fifo_din、fifo_wren）；`axis_buffer_sc`（fifo_din、fifo_wren）；本層邏輯「本層邏輯」（gbx_axis_*）；`latency_buffer`（wren_latency）；`latency_buffer`（wren_latency）
- 參數：`DIN_WIDTH = IN_DWIDTH`、`DOUT_WIDTH = CENTER_WIDTH`、`W_USER = IN_W_USER`
- 原始碼：[L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L90-L94)

### `axis_buffer_cdc`（dc_fifo_stub）

`DUAL_CLOCK = 1` 時的資料 FIFO：輸入時脈寫、輸出時脈讀。

- 輸入來自：`axis_buffer_sc`（fifo_rden）；`u_axis_in_gearbox`（fifo_din、fifo_wren）
- 輸出送往：本模組的輸出埠（o_fifo_aempty 等 4 條）；`latency_buffer`（latency_offset_in 等 3 條）；`latency_buffer`（latency_offset_in 等 3 條）；`u_axis_reg`（cdc_axis_tdata 等 5 條）；`axis_buffer_sc`（fifo_rden）
- 參數：`DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = "BLOCK"`
- 所在區塊：if（DUAL_CLOCK == 1）
- 原始碼：[L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L142-L149)

### `axis_buffer_sc`（sc_fifo）

`DUAL_CLOCK = 0` 時的資料 FIFO：單一時脈。

- 輸入來自：`axis_buffer_cdc`（fifo_rden）；`u_axis_in_gearbox`（fifo_din、fifo_wren）
- 輸出送往：本模組的輸出埠（o_fifo_aempty 等 4 條）；`latency_buffer`（latency_offset_in 等 3 條）；`latency_buffer`（latency_offset_in 等 3 條）；`u_axis_reg`（cdc_axis_tdata 等 5 條）；`axis_buffer_cdc`（fifo_rden）
- 參數：`DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = "BLOCK"`
- 所在區塊：if（DUAL_CLOCK == 0）
- 原始碼：[L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L172-L178)

### `u_pkt_cnt_sync`（data_sync）

`WAIT2SEND` 且雙時脈時，把寫入端的封包計數（Gray code）同步到讀出端，用來判斷 FIFO 內是否有完整封包。

- 輸入來自：本層邏輯「本層邏輯」（in_pkt_cnt_gray_r）
- 輸出送往：本層邏輯「本層邏輯」（in_pkt_cnt_gray_sync）
- 參數：`DATA_WIDTH = PKT_CNT_WIDTH`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`
- 所在區塊：if `g_wait2send`（WAIT2SEND）；if `g_dual_clock`（DUAL_CLOCK == 1）
- 原始碼：[L301](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L301-L305)

### `latency_buffer`（dc_fifo_stub）

`LATENCY_CNT > 0` 時存每個封包的延遲偏移；雙時脈時用 `dc_fifo_stub`，單時脈時用 `sc_fifo`。

- 輸入來自：`latency_buffer`（rden_latency）；`axis_buffer_cdc`（latency_offset_in 等 3 條）；`axis_buffer_sc`（latency_offset_in 等 3 條）；`u_axis_in_gearbox`（wren_latency）；`u_latency_cdc`（latency_offset_in）；`u_axis_reg`（rden_latency）
- 輸出送往：`latency_buffer`（rden_latency）；本層邏輯「本層邏輯」（latency_offset_out、rdval_latency）
- 參數：`DATA_WIDTH = LATENCY_CNT_WIDTH`、`FIFO_DEPTH = 8`
- 所在區塊：if（LATENCY_CNT > 0）；if（DUAL_CLOCK == 1）
- 原始碼：[L390](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L390-L393)

### `u_latency_cdc`（reg_cdc）

把延遲計數從輸出時脈送回輸入時脈。

- 輸入來自：本層邏輯「本層邏輯」（latency_cnt）
- 輸出送往：`latency_buffer`（latency_offset_in）；`latency_buffer`（latency_offset_in）
- 參數：`NBITS = 8`、`REG_RST_VALUE = '0`
- 所在區塊：if（LATENCY_CNT > 0）；if（DUAL_CLOCK == 1）
- 原始碼：[L415](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L415-L418)

### `latency_buffer`（sc_fifo）

`LATENCY_CNT > 0` 時存每個封包的延遲偏移；雙時脈時用 `dc_fifo_stub`，單時脈時用 `sc_fifo`。

- 輸入來自：`latency_buffer`（rden_latency）；`axis_buffer_cdc`（latency_offset_in 等 3 條）；`axis_buffer_sc`（latency_offset_in 等 3 條）；`u_axis_in_gearbox`（wren_latency）；`u_latency_cdc`（latency_offset_in）；`u_axis_reg`（rden_latency）
- 輸出送往：`latency_buffer`（rden_latency）；本層邏輯「本層邏輯」（latency_offset_out、rdval_latency）
- 參數：`DATA_WIDTH = LATENCY_CNT_WIDTH`、`FIFO_DEPTH = 8`
- 所在區塊：if（LATENCY_CNT > 0）；if（DUAL_CLOCK == 0）
- 原始碼：[L430](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L430-L433)

### `u_axis_reg`（axis_reg）

FIFO 讀出端的暫存級（可設定是否有 skid buffer）。

- 輸入來自：`axis_buffer_cdc`（cdc_axis_tdata 等 5 條）；`axis_buffer_sc`（cdc_axis_tdata 等 5 條）
- 輸出送往：`u_axis_out_gearbox`（reg_axis_*）；本層邏輯「本層邏輯」（reg_axis_tkcnt_*）；`latency_buffer`（rden_latency）；`latency_buffer`（rden_latency）
- 參數：`DWIDTH = CENTER_WIDTH + CENTER_KEEP_CNT_WIDTH + CENTER_WUSER + 1`、`SKID = OUTPUT_SKID`
- 原始碼：[L470](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L470-L473)

### `u_axis_out_gearbox`（axis_gearbox）

輸出端的寬度轉換：FIFO 寬度轉成 `OUT_DWIDTH`。

- 輸入來自：`u_axis_reg`（reg_axis_*）；本層邏輯「本層邏輯」（reg_axis_*）
- 輸出送往：埠 `o_axis_tx_*`（o_axis_tx_*）
- 參數：`DIN_WIDTH = CENTER_WIDTH`、`DOUT_WIDTH = OUT_DWIDTH`、`W_USER = CENTER_WUSER`、`USER_LAST_BEAT_MASK = CENTER_USER_LAST_BEAT_MASK`
- 原始碼：[L494](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L494-L499)

### 本層邏輯「本層邏輯」

這段是 axis_buffer 的封包計數與延遲控制。(1) `gbx_axis_tkcnt` 把 gearbox 輸出的 `tkeep` 轉成「最後一個有效 byte 的索引」，跟資料一起存進 FIFO；讀出端再把 `reg_axis_tkcnt` 還原成連續的 `reg_axis_tkeep`（索引以下全 1）——FIFO 裡只存索引，省寬度。(2) 寫入端每寫完一個封包，封包計數（Gray code）`in_pkt_cnt_gray` 打一拍成 `in_pkt_cnt_gray_r` 送到 `u_pkt_cnt_sync` 跨到讀出端；讀出端比較同步後的計數與自己的 `out_pkt_cnt_gray_nxt`，不同就表示有完整封包可讀（`packet_available`），所以輸出一律是整包。(3) `wait_latency` / `latency_cnt`：FIFO 空或剛送完一包時進入等待，計數到 `LATENCY_CNT` 才再開始讀；之後的封包用 `latency_buffer` 存下的偏移（`latency_offset_out`）接續，讓封包之間保持固定延遲。

- 輸入來自：`u_axis_in_gearbox`（gbx_axis_*）；`u_pkt_cnt_sync`（in_pkt_cnt_gray_sync）；`latency_buffer`（latency_offset_out、rdval_latency）；`latency_buffer`（latency_offset_out、rdval_latency）；`u_axis_reg`（reg_axis_tkcnt_*）
- 輸出送往：`u_pkt_cnt_sync`（in_pkt_cnt_gray_r）；`u_latency_cdc`（latency_cnt）；`u_axis_out_gearbox`（reg_axis_*）
- 詳細說明：[本層邏輯](axis_buffer-logic.md)

## 運作細節

機制專頁：

- [路徑與 WAIT2SEND](axis_buffer-path.md)：寬度只在兩端轉換（輸入端放寬、輸出端縮窄），中間 FIFO 可單時脈或跨時脈

### `axis_buffer`

| 參數 | 說明 |
|---|---|
| `IN_DWIDTH` / `OUT_DWIDTH` | 兩端寬度；中間 FIFO 寬度取較大者 |
| `BUF_DEPTH` | FIFO entry 數（向上取 2 的冪次） |
| `WAIT2SEND` | 1 = 整包進入後才輸出 |
| `DUAL_CLOCK` | 1 = `dc_fifo_stub`，0 = `sc_fifo` |
| `NO_BACKPRESSURE` | 1 = 輸入永遠 `tready` |
| `ALMOST_FULL_DEPTH` | `o_fifo_afull` 門檻 |
| `LATENCY_CNT` | > 0 時控制封包間的固定延遲（未分析） |

- FIFO 裡 `tkeep` 存成最高有效 byte 的 index，假設 `tkeep` 是連續低位 1。
- `WAIT2SEND`：輸入端每寫入一個 `tlast` 計數 + 1，雙時脈時以 Gray code 經 2 級同步器送到輸出端；計數不同代表有完整封包可讀。送出 `tlast` 的那一拍不預讀，所以封包間至少一拍空檔。
- `NO_BACKPRESSURE = 1`：FIFO 滿時 `sc_fifo` 丟掉 beat（`wr_en = wr & ~full`），但 `WAIT2SEND` 的封包計數 `in_pkt_cnt` 加的是 `fifo_wren && tlast`，`fifo_wren` 不看 `full`。
- `NO_BACKPRESSURE = 0` 但 `o_axis_rx_tready` 沒有接出去時（Bridge 的 host RX 緩衝）：almost full 後 `gbx_axis_tready = 0`，上游送來的 beat 不寫入，`tlast` 也不計數。

`sensor_tx/axis_buffer_tx.sv` 是它的修改版：拿掉 `WAIT2SEND`、輸入端 `tready` 綁 1、讀出端等下游 `tready` 才預讀，讓輸出 `tvalid` 連續。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `DUAL_CLOCK`

| 值 | RTL 行為 |
|---|---|
| `1` | FIFO 用 `dc_fifo_stub`（`in_clk` 寫、`out_clk` 讀）；`WAIT2SEND` 的封包計數以 Gray code 跨時脈同步；`LATENCY_CNT` 的延遲值也經一個深度 8 的 `dc_fifo_stub` 傳遞。 |
| `0` | FIFO 用 `sc_fifo`，讀寫都在 `in_clk`；封包計數與延遲值直接比較，不需同步。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `DUAL_CLOCK == 1` | `axis_buffer_cdc`（dc_fifo_stub） | [L141–L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L141-L170) |
| `DUAL_CLOCK == 0` | `axis_buffer_sc`（sc_fifo） | [L171–L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L171-L196) |
| `DUAL_CLOCK == 1` | `u_pkt_cnt_sync`（data_sync） | [L283–L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L283-L312) |
| `DUAL_CLOCK == 1` | `latency_buffer`（dc_fifo_stub）、`u_latency_cdc`（reg_cdc） | [L389–L428](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L389-L428) |
| `DUAL_CLOCK == 0` | `latency_buffer`（sc_fifo） | [L429–L450](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L429-L450) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L313–L316](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L313-L316)

設定值：

- `DUAL_CLOCK` 預設 `0`
- `data_gen` 的 `u_axis_buffer` 傳入 `0`
- `ecb_rdwr_ctrl` 的 `u_axis_buffer` 傳入 `0`
- `virtual_port` 的 `axis_buffer` 傳入 `1`
- `ptp_ingress` 的 `u_axis_buffer` 傳入 `1`
- `bridge_pkt_proc` 的 `u_axis_sif_tx_buffer` 傳入 `1`
- `HOLOLINK_top` 的 `u_axis_sif_rx_buffer` 傳入 `1`

### `WAIT2SEND`

| 值 | RTL 行為 |
|---|---|
| 非 0 | 寫端計數已寫入的 tlast（`in_pkt_cnt`），讀端計數已送出的封包（`out_pkt_cnt`）；兩者不同才 `clear_to_send = 1`，也就是 FIFO 內有完整封包才開始讀；送完最後一拍時不預取下一包。 |
| `0` | `clear_to_send = 1`，FIFO 非空就讀。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `WAIT2SEND` | `u_pkt_cnt_sync`（data_sync） | [L255–L317](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L255-L317) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L318–L320](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L318-L320)

設定值：

- `WAIT2SEND` 預設 `0`
- `data_gen` 的 `u_axis_buffer` 傳入 `0`
- `ecb_rdwr_ctrl` 的 `u_axis_buffer` 傳入 `1`
- `virtual_port` 的 `axis_buffer` 傳入 `0`
- `roce_ack` 的 `u_axis_out_buffer` 傳入 `0`
- `bridge_pkt_proc` 的 `u_axis_hif_rx_buffer` 傳入 `1`
- `bridge_pkt_proc` 的 `u_axis_hif_tx_buffer` 傳入 `1`
- `bridge_pkt_proc` 的 `u_axis_sif_tx_buffer` 傳入 `1`
- `rx_ls_parser` 的 `u_axis_buffer` 傳入 `1`
- `rx_parser` 的 `u_axis_inp_buffer` 傳入 `1`
- `rx_parser` 的 `u_axis_out_buffer` 傳入 `0`
- `HOLOLINK_top` 的 `u_axis_sif_rx_buffer` 傳入 `1`

### `LATENCY_CNT`

| 條件 | RTL 行為 |
|---|---|
| `LATENCY_CNT > 0` | 封包間插入延遲：寫端記錄每包起點的偏移，讀端每包送完後 `wait_latency = 1`，`latency_cnt` 數到 `LATENCY_CNT`（加上偏移）才放行下一包。 |
| `0` | `wait_latency = 0`，不延遲。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `LATENCY_CNT > 0` | `latency_buffer`（dc_fifo_stub）、`u_latency_cdc`（reg_cdc）、`latency_buffer`（sc_fifo） | [L347–L451](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L347-L451) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L452–L454](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L452-L454)

設定值：

- `LATENCY_CNT` 預設 `0`

## 參考

<details markdown="1"><summary>參數（13）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `IN_DWIDTH` | `64` |  |
| `OUT_DWIDTH` | `8` |  |
| `BUF_DEPTH` | `256` |  |
| `WAIT2SEND` | `0` |  |
| `LATENCY_CNT` | `0` |  |
| `DUAL_CLOCK` | `0` |  |
| `W_USER` | `1` |  |
| `ALMOST_FULL_DEPTH` | `BUF_DEPTH * 7 / 8` |  |
| `ALMOST_EMPTY_DEPTH` | `BUF_DEPTH / 8` |  |
| `OUTPUT_SKID` | `1` |  |
| `NO_BACKPRESSURE` | `0` |  |
| `OUT_W_USER` | `W_USER` |  |
| `USER_LAST_BEAT_MASK` | `'0` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`data_gen`](../data_gen/README.md) | [`u_axis_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L293) | `IN_DWIDTH = W_DATA`、`OUT_DWIDTH = W_DATA`、`WAIT2SEND = 0`、`BUF_DEPTH = 16`、`DUAL_CLOCK = 0`、`OUTPUT_SKID = '0` |
| [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md) | [`u_axis_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L513) | `IN_DWIDTH = 8`、`OUT_DWIDTH = AXI_DWIDTH`、`WAIT2SEND = 1`、`BUF_DEPTH = MTU`、`ALMOST_FULL_DEPTH = MTU-40`、`DUAL_CLOCK = 0` |
| [`virtual_port`](../packetizer_top/virtual_port.md) | [`axis_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L220) | `IN_DWIDTH = VP_SIZE`、`OUT_DWIDTH = DOUT_WIDTH`、`BUF_DEPTH = WR_VP_DEPTH`、`WAIT2SEND = 0`、`DUAL_CLOCK = 1`、`ALMOST_FULL_DEPTH = AF_FLAG`、`ALMOST_EMPTY_DEPTH = AE_FLAG`、`OUTPUT_SKID = 1`、`NO_BACKPRESSURE = 1` |
| [`ptp_ingress`](../ptp_top/ptp_ingress.md) | [`u_axis_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L119) | `IN_DWIDTH = AXI_DWIDTH`、`OUT_DWIDTH = AXI_DWIDTH`、`DUAL_CLOCK = 1`、`BUF_DEPTH = BUF_DEPTH`、`W_USER = W_USER` |
| [`roce_ack`](../rx_parser/roce_ack.md) | [`u_axis_out_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L620) | `IN_DWIDTH = W_DATA`、`OUT_DWIDTH = W_DATA`、`WAIT2SEND = 0`、`BUF_DEPTH = FIFO_DEPTH`、`OUTPUT_SKID = 0`、`W_USER = W_USER`、`NO_BACKPRESSURE = 0` |
| [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) | [`u_axis_hif_rx_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L189) | `IN_DWIDTH = AXI_DWIDTH`、`OUT_DWIDTH = AXI_DWIDTH`、`WAIT2SEND = 1`、`W_USER = 2` |
| [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) | [`u_axis_hif_tx_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L582) | `IN_DWIDTH = AXI_DWIDTH`、`OUT_DWIDTH = AXI_DWIDTH`、`WAIT2SEND = 1`、`BUF_DEPTH = HOST_BUF_DEPTH`、`ALMOST_FULL_DEPTH = HOST_BUF_DEPTH / 2`、`NO_BACKPRESSURE = 1` |
| [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) | [`u_axis_sif_tx_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L678) | `IN_DWIDTH = AXI_DWIDTH`、`OUT_DWIDTH = W_SIF_TX[i]`、`WAIT2SEND = 1`、`BUF_DEPTH = HOST_BUF_DEPTH`、`ALMOST_FULL_DEPTH = HOST_BUF_DEPTH / 2`、`NO_BACKPRESSURE = 1`、`DUAL_CLOCK = 1` |
| [`rx_ls_parser`](../rx_ls_parser/README.md) | [`u_axis_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L602) | `IN_DWIDTH = AXI_LS_DWIDTH`、`OUT_DWIDTH = AXI_DWIDTH`、`WAIT2SEND = 1`、`BUF_DEPTH = FIFO_DEPTH`、`W_USER = W_NUM_HOST+AXI_UWIDTH` |
| [`rx_parser`](../rx_parser/README.md) | [`u_axis_inp_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L679) | `IN_DWIDTH = AXI_DWIDTH`、`OUT_DWIDTH = AXI_DWIDTH`、`WAIT2SEND = 1`、`BUF_DEPTH = INP_FIFO_DEPTH`、`OUTPUT_SKID = '0`、`NO_BACKPRESSURE = 1` |
| [`rx_parser`](../rx_parser/README.md) | [`u_axis_out_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L794) | `IN_DWIDTH = AXI_DWIDTH`、`OUT_DWIDTH = AXI_LS_DWIDTH`、`WAIT2SEND = 0`、`BUF_DEPTH = LS_FIFO_DEPTH`、`W_USER = 17 + NUM_LS_INST`、`OUTPUT_SKID = '1`、`ALMOST_FULL_DEPTH = RLS_AFULL_DEPTH`、`NO_BACKPRESSURE = 1` |
| [`HOLOLINK_top`](../README.md) | [`u_axis_sif_rx_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1191) | `IN_DWIDTH = SIF_RX_WIDTH[m2]`、`OUT_DWIDTH = `HOST_WIDTH`、`WAIT2SEND = 1`、`BUF_DEPTH = HOST_BUF_DEPTH`、`W_USER = 2`、`DUAL_CLOCK = 1` |

</details>

<details markdown="1"><summary>連線明細（31）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `latency_buffer` | `latency_buffer` | rden_latency | `rden_latency` |
| `latency_buffer` | `latency_buffer` | rden_latency | `rden_latency` |
| `axis_buffer_cdc` | `其他（輸出）` | o_fifo_aempty 等 4 條 | `o_fifo_aempty`、`o_fifo_afull`、`o_fifo_empty`、`o_fifo_full` |
| `axis_buffer_sc` | `其他（輸出）` | o_fifo_aempty 等 4 條 | `o_fifo_aempty`、`o_fifo_afull`、`o_fifo_empty`、`o_fifo_full` |
| `axis_buffer_cdc` | `latency_buffer` | latency_offset_in 等 3 條 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_cdc` | `latency_buffer` | latency_offset_in 等 3 條 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_sc` | `latency_buffer` | latency_offset_in 等 3 條 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_sc` | `latency_buffer` | latency_offset_in 等 3 條 | `latency_offset_in`、`rden_latency`、`wren_latency` |
| `axis_buffer_cdc` | `u_axis_reg` | cdc_axis_tdata 等 5 條 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_sc` | `u_axis_reg` | cdc_axis_tdata 等 5 條 | `cdc_axis_tdata`、`cdc_axis_tkcnt`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `axis_buffer_cdc` | `axis_buffer_sc` | fifo_rden | `fifo_rden` |
| `axis_buffer_sc` | `axis_buffer_cdc` | fifo_rden | `fifo_rden` |
| `u_axis_in_gearbox` | `axis_buffer_cdc` | fifo_din、fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `axis_buffer_sc` | fifo_din、fifo_wren | `fifo_din`、`fifo_wren` |
| `u_axis_in_gearbox` | `本層邏輯` | gbx_axis_* | `gbx_axis_tkeep` |
| `u_axis_in_gearbox` | `latency_buffer` | wren_latency | `wren_latency` |
| `u_axis_in_gearbox` | `latency_buffer` | wren_latency | `wren_latency` |
| `i_axis_rx_*（輸入）` | `u_axis_in_gearbox` | i_axis_rx_* | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `u_pkt_cnt_sync` | `本層邏輯` | in_pkt_cnt_gray_sync | `in_pkt_cnt_gray_sync` |
| `u_latency_cdc` | `latency_buffer` | latency_offset_in | `latency_offset_in` |
| `u_latency_cdc` | `latency_buffer` | latency_offset_in | `latency_offset_in` |
| `latency_buffer` | `本層邏輯` | latency_offset_out、rdval_latency | `latency_offset_out`、`rdval_latency` |
| `latency_buffer` | `本層邏輯` | latency_offset_out、rdval_latency | `latency_offset_out`、`rdval_latency` |
| `u_axis_out_gearbox` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `u_axis_reg` | `u_axis_out_gearbox` | reg_axis_* | `reg_axis_tdata`、`reg_axis_tlast`、`reg_axis_tuser`、`reg_axis_tvalid` |
| `u_axis_reg` | `本層邏輯` | reg_axis_tkcnt_* | `reg_axis_tkcnt` |
| `本層邏輯` | `u_pkt_cnt_sync` | in_pkt_cnt_gray_r | `in_pkt_cnt_gray_r` |
| `本層邏輯` | `u_latency_cdc` | latency_cnt | `latency_cnt` |
| `本層邏輯` | `u_axis_out_gearbox` | reg_axis_* | `reg_axis_tkeep` |
| `u_axis_reg` | `latency_buffer` | rden_latency | `rden_latency` |
| `u_axis_reg` | `latency_buffer` | rden_latency | `rden_latency` |

</details>

<details markdown="1"><summary>埠（20）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `in_clk` | 輸入 | 1 |
| `in_rst` | 輸入 | 1 |
| `out_clk` | 輸入 | 1 |
| `out_rst` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[IN_DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | `[IN_W_USER-1:0]` |
| `i_axis_rx_tkeep` | 輸入 | `[(IN_DWIDTH/8)-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_fifo_aempty` | 輸出 | 1 |
| `o_fifo_afull` | 輸出 | 1 |
| `o_fifo_empty` | 輸出 | 1 |
| `o_fifo_full` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[OUT_DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[OUT_W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[(OUT_DWIDTH/8)-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

</details>

被誰使用：[`data_gen`](../data_gen/README.md)（`u_axis_buffer`）；[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`u_axis_buffer`）；[`virtual_port`](../packetizer_top/virtual_port.md)（`axis_buffer`）；[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`u_axis_buffer`）；[`roce_ack`](../rx_parser/roce_ack.md)（`u_axis_out_buffer`）；[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_axis_hif_rx_buffer`、`u_axis_hif_tx_buffer`、`u_axis_sif_tx_buffer`）；[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_axis_buffer`）；[`rx_parser`](../rx_parser/README.md)（`u_axis_inp_buffer`、`u_axis_out_buffer`）；[`HOLOLINK_top`](../README.md)（`u_axis_sif_rx_buffer`）
