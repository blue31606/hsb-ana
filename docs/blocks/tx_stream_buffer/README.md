# `tx_stream_buffer`

位置：[`HOLOLINK_top`](../README.md) › **`tx_stream_buffer`**（`u_tx_stream_buffer`）

## 功能綜觀

每個 sensor TX 一份，把 host 時脈下以封包突發到達的資料，轉成感測器時脈下連續輸出的串流。

資料先寫入雙時脈 FIFO，預填到 almost-full 後才開始輸出；FIFO 到 almost-full 時要求 host 暫停（PAUSE），降到 almost-empty 時解除。另記錄水位與溢位、欠位狀態。

原始碼：[`fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv)（353 行）。分類：封包資料路徑。

## 方塊圖

[![tx_stream_buffer block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_sensor_tx_data_regs` | [`s_apb_reg`](../lib/s_apb_reg.md) | 本模組的 APB 暫存器：輸出致能、pause 致能、軟體門檻、pause 對應的 host 埠、pause quanta |
| `u_afull_seen_sync` | [`data_sync`](../lib/data_sync.md) | 把「已預填到 almost-full」旗標從 HIF 時脈同步到感測器時脈 |
| `u_axis_tx_buffer` | [`axis_buffer_tx`](axis_buffer_tx.md) | 雙時脈資料 FIFO：HIF 時脈寫入、感測器時脈讀出，並做寬度轉換（`HOST_DWIDTH` → `SENSOR_DWIDTH`） |
| `u_dbg_en_sync` | [`data_sync`](../lib/data_sync.md) | 把 debug 輸出致能同步到感測器時脈 |
| 本層邏輯「門檻・預填・pause 遲滯」 | — | 緩衝門檻、預填與 pause 遲滯：FIFO 高於門檻時發出 pause 請求，低於下限才解除（`afull_seen`）。 |

### `u_sensor_tx_data_regs`（s_apb_reg）

本模組的 APB 暫存器：輸出致能、pause 致能、軟體門檻、pause 對應的 host 埠、pause quanta；狀態字為水位與溢位記錄。

- 輸入來自：埠 `APB`（APB）；本層邏輯「門檻・預填・pause 遲滯」（stat_reg）
- 輸出送往：`u_dbg_en_sync`（dbg_ena_output）；本模組的輸出埠（o_eth_pause、o_pause_quanta）
- 參數：`N_CTRL = N_CTRL_REG`、`N_STAT = N_STAT_REG`
- 原始碼：[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L118-L121)

### `u_afull_seen_sync`（data_sync）

把「已預填到 almost-full」旗標從 HIF 時脈同步到感測器時脈；同步後才允許 FIFO 讀出。

- 輸入來自：本層邏輯「門檻・預填・pause 遲滯」（afull_seen）
- 輸出送往：埠 `o_axis_*`（o_axis_tvalid）；`u_axis_tx_buffer`（axis_buffer_tx_tready）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`
- 原始碼：[L134](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L134-L139)

### `u_axis_tx_buffer`（axis_buffer_tx）

雙時脈資料 FIFO：HIF 時脈寫入、感測器時脈讀出，並做寬度轉換（`HOST_DWIDTH` → `SENSOR_DWIDTH`）；目前的資料量 `buffer_count` 給本層邏輯。

- 輸入來自：埠 `i_axis_*`（i_axis_*）；`u_afull_seen_sync`（axis_buffer_tx_tready）；`u_dbg_en_sync`（axis_buffer_tx_tready）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；本層邏輯「門檻・預填・pause 遲滯」（buffer_count）
- 參數：`IN_DWIDTH = HOST_DWIDTH`、`OUT_DWIDTH = SENSOR_DWIDTH`、`BUF_DEPTH = FIFO_DEPTH`、`DUAL_CLOCK = 1`
- 原始碼：[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L150-L156)

### `u_dbg_en_sync`（data_sync）

把 debug 輸出致能同步到感測器時脈；為 1 時不等預填直接放行 FIFO 輸出。

- 輸入來自：`u_sensor_tx_data_regs`（dbg_ena_output）
- 輸出送往：`u_axis_tx_buffer`（axis_buffer_tx_tready）
- 參數：`DATA_WIDTH = 1`
- 原始碼：[L328](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L328-L330)

### 本層邏輯「門檻・預填・pause 遲滯」

緩衝門檻、預填與 pause 遲滯：FIFO 高於門檻時發出 pause 請求，低於下限才解除（`afull_seen`）。

- 輸入來自：`u_axis_tx_buffer`（buffer_count）
- 輸出送往：`u_afull_seen_sync`（afull_seen）；本模組的輸出埠（o_stx_is_ready）；`u_sensor_tx_data_regs`（stat_reg）
- 詳細說明：[門檻・預填・pause 遲滯](tx_stream_buffer-logic.md)

## 運作細節

| 項目 | 值 |
|---|---|
| 原始碼 | [`sensor_tx/tx_stream_buffer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv)（352 行）、[`axis_buffer_tx.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv)、[`pause_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv) |
| 實例 | [`HOLOLINK_top.sv#L1688`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1688)（每個 SIF TX）、`pause_gen` 在 [L1740](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1740)（每個 host 埠） |
| 時脈 | 寫入 `i_hif_clk`、讀出 `i_sif_clk`、暫存器 `i_apb_clk` |

### 介面

| 方向 | 名稱 | 時脈 | 說明 |
|---|---|---|---|
| in | `i_axis_*` | HIF | `sensor_tx_pkt_proc` 輸出，沒有 `tready`。`tuser` 1 bit |
| out | `o_axis_*` | SIF | 送給板級的感測器 TX IP |
| in | `i_axis_tready` | SIF | 感測器端背壓 |
| out | `o_eth_pause[NUM_HOSTS-1:0]` | HIF | 給 `pause_gen` |
| out | `o_pause_quanta[15:0]` | HIF | |
| out | `o_stx_is_ready` | HIF | = `!pause`，給 `roce_ack` |

### 行為

#### FIFO（`axis_buffer_tx`）

`axis_buffer_tx` 是 `lib_axis/axis_buffer` 的修改版（檔頭註解 [L16–L21](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L16-L21)）：

- 沒有 `WAIT2SEND`：不等整包，資料進來就可以出去。
- 輸入端 `gbx_axis_tready` 綁 1（[L248](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L248)）：不能背壓。FIFO 滿時 `dc_fifo` 的 `wr_en = wr & ~full` 直接丟掉 beat。
- 寬度轉換：中間 FIFO 的寬度取兩端較寬者。HOST 較寬時（CPNX100：64 → 32），轉換在 FIFO **之後**做，FIFO 吸收寬度差帶來的速率差。
- `tkeep` 在 FIFO 裡存成「最高有效 byte 的 index」，假設 `tkeep` 是連續的低位 1。
- 讀出端有 `axis_reg` skid buffer，讓 `tvalid` 不會因為 FIFO 讀取延遲而斷續。

#### 預填與輸出閘控

[L146–L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L146-L147)：

```systemverilog
assign axis_buffer_tx_tready = (afull_seen_sync & i_axis_tready) || dbg_ena_output_sync;
assign o_axis_tvalid         = afull_seen_sync & axis_buffer_tvalid;
```

`afull_seen`（[L233–L255](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L233-L255)）：

| 條件 | `afull_seen` |
|---|---|
| `tx_data_output_ena = 0` | 清 0 |
| `tx_data_output_ena = 1` 且 `buffer_afull` | 設 1，之後保持 |

所以啟用後，FIFO 第一次達到 almost full 才開始輸出，之後就算水位下降也繼續輸出（不會再等預填）。`afull_seen` 在 HIF 時脈產生，經 2 級 `data_sync` 到 SIF 時脈。

#### 門檻

[L200–L230](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L200-L230)：

| | Almost full | Almost empty |
|---|---|---|
| Reset 後 | `FIFO_DEPTH − FIFO_DEPTH/4`（CPNX100：3072） | `FIFO_DEPTH/4`（1024） |
| 軟體設定 | `ctrl[1]` | `ctrl[2]` |
| 比較 | `buffer_count >= afull_thresh` | `buffer_count <= aempty_thresh` |

軟體值只在 `prog_thresh_ena`（`ctrl[0][2]`）**上升緣**載入。`buffer_count` 是寫入端（HIF）計數。

#### Pause

[L258–L279](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L258-L279)：

```systemverilog
if (pause_ena) begin
  if (buffer_afull)       pause <= 1'b1;
  else if (buffer_aempty) pause <= 1'b0;
end else pause <= 0;
assign o_eth_pause    = {NUM_HOSTS{pause}} & host_pause_mapping;
assign o_stx_is_ready = !pause;
```

遲滯：到 almost full 開始 pause，降到 almost empty 才解除。

`HOLOLINK_top` 把所有 SIF TX 的 `o_eth_pause` 依 host 埠 OR 起來（[L1729–L1736](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1729-L1736)），每個 host 埠一個 `pause_gen`。

#### `pause_gen`

- 產生 802.3x PAUSE：dest `01:80:C2:00:00:01`、EtherType `0x8808`、opcode `0x0001`、補到 60 byte（[L53–L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L53-L57)）。
- `i_start` 期間依 quanta 倒數（每 quanta = 512 bit time，換算成時脈數），倒數完再送一次，維持 pause。
- `i_start` 從 1 變 0 時送 quanta = 0 的 PAUSE，通知對方恢復。
- quanta：`ctrl[4][15:0]` 的值沒有改變過時用 `0xFFFF`（寫入與 reset 值相同的 0 不算改變），寫過後用 `ctrl[4][15:0]`（[L338–L350](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L338-L350)）。

#### 統計

[L282–L326](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L282-L326)：

| 統計 | 更新條件 |
|---|---|
| `high_watermark` | 啟用後的最大 `buffer_count` |
| `low_watermark` | `afull_seen` 後的最小值；碰到 0 時重設為全 1 |
| `saw_overflow` | `afull_seen` 且 `buffer_count == FIFO_DEPTH − 1` |
| `saw_underflow` | `afull_seen` 且 `buffer_count == 0` |

`tx_data_output_ena = 0` 或 `stat_rst` 時清除。

### 時序

![tx_stream_buffer 時序](../timing/tx_stream_buffer.svg)

預設門檻、`pause_ena = 1` 的示意。依 RTL 推導，未經模擬。重點：

- 輸出在 `afull_seen_sync` 拉高後才開始（第 11 拍），比 `afull_seen` 晚 2 個 SIF 時脈。
- Pause 從第 11 拍到第 21 拍：中間 `buffer_afull` 掉下又拉起都不影響，直到 `buffer_aempty` 才解除。

### 參數調整

這個模組不解析協定，只處理 AXIS 串流，調整重點：

| 項目 | 說明 |
|---|---|
| `FIFO_DEPTH` | 依下游一次不可中斷的傳輸長度與 Ethernet 抖動決定，至少要放得下預填量加上一次完整傳輸 |
| 預填門檻 | 下游一旦開始就不能中斷時，預填量要大於「最長 Ethernet 到達間隔 × SIF 輸出速率」 |
| `pause_ena` | 網路不使用 PAUSE 時設 0 |
| `tuser` | 目前 1 bit；要帶更多旁帶資訊需加寬 `W_USER` |
| 監控 | `saw_underflow`、`low_watermark` 反映 Ethernet 供應是否足夠 |

## 暫存器

[暫存器位址與欄位](tx_stream_buffer-regs.md)：`u_sensor_tx_data_regs`，共 8 個暫存器。

## 參考

<details markdown="1"><summary>參數（5）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `HOST_DWIDTH` | `512` |  |
| `NUM_HOSTS` | `1` |  |
| `SENSOR_DWIDTH` | `128` |  |
| `FIFO_DEPTH` | `8192` |  |
| `MTU` | `1500` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_tx_stream_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1695) | `HOST_DWIDTH = `HOST_WIDTH`、`NUM_HOSTS = `HOST_IF_INST`、`SENSOR_DWIDTH = SIF_TX_WIDTH[i]`、`FIFO_DEPTH = SIF_TX_BUF_SIZE [i]`、`MTU = `HOST_MTU` |

</details>

<details markdown="1"><summary>連線明細（12）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_afull_seen_sync` | `o_axis_*（輸出）` | o_axis_tvalid | `o_axis_tvalid` |
| `u_axis_tx_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_axis_tx_buffer` | `門檻・預填・pause 遲滯` | buffer_count | `buffer_count` |
| `u_sensor_tx_data_regs` | `u_dbg_en_sync` | dbg_ena_output | `dbg_ena_output` |
| `u_sensor_tx_data_regs` | `其他（輸出）` | o_eth_pause、o_pause_quanta | `o_eth_pause`、`o_pause_quanta` |
| `APB（輸入）` | `u_sensor_tx_data_regs` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_axis_tx_buffer` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `門檻・預填・pause 遲滯` | `u_afull_seen_sync` | afull_seen | `afull_seen` |
| `門檻・預填・pause 遲滯` | `其他（輸出）` | o_stx_is_ready | `o_stx_is_ready` |
| `門檻・預填・pause 遲滯` | `u_sensor_tx_data_regs` | stat_reg | `stat_reg` |
| `u_afull_seen_sync` | `u_axis_tx_buffer` | axis_buffer_tx_tready | `axis_buffer_tx_tready` |
| `u_dbg_en_sync` | `u_axis_tx_buffer` | axis_buffer_tx_tready | `axis_buffer_tx_tready` |

</details>

<details markdown="1"><summary>埠（22）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_hif_clk` | 輸入 | 1 |
| `i_hif_rst` | 輸入 | 1 |
| `i_sif_clk` | 輸入 | 1 |
| `i_sif_rst` | 輸入 | 1 |
| `i_apb_clk` | 輸入 | 1 |
| `i_apb_rst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_axis_tvalid` | 輸入 | 1 |
| `i_axis_tdata` | 輸入 | `[HOST_DWIDTH-1:0]` |
| `i_axis_tlast` | 輸入 | 1 |
| `i_axis_tuser` | 輸入 | 1 |
| `i_axis_tkeep` | 輸入 | `[HOST_KEEP_WIDTH-1:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[SENSOR_DWIDTH-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | 1 |
| `o_axis_tkeep` | 輸出 | `[SENSOR_KEEP_WIDTH-1:0]` |
| `i_axis_tready` | 輸入 | 1 |
| `o_eth_pause` | 輸出 | `[NUM_HOSTS-1:0]` |
| `o_pause_quanta` | 輸出 | `[15:0]` |
| `o_stx_is_ready` | 輸出 | 1 |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`u_tx_stream_buffer`）
