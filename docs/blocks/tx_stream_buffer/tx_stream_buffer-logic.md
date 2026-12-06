# `tx_stream_buffer`：門檻・預填・pause 遲滯

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › **門檻・預填・pause 遲滯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形），afull_seen。回到模組頁：[`tx_stream_buffer`](README.md)。

## 概要

緩衝門檻、預填與 pause 遲滯：FIFO 高於門檻時發出 pause 請求，低於下限才解除（`afull_seen`）。

## 運作

### 控制暫存器欄位（[L184–L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L184-L192)）

| 欄位 | 名稱 | 作用 |
|---|---|---|
| `ctrl_reg[0][0]` | `tx_data_output_ena` | 允許輸出；為 0 時 seen 旗標、水位與溢位記錄全部清除 |
| `ctrl_reg[0][1]` | `pause_ena` | 允許產生 pause |
| `ctrl_reg[0][2]` | `prog_thresh_ena` | 上升沿時載入軟體門檻 |
| `ctrl_reg[0][4]` | `stat_rst` | 清除水位與溢位記錄 |
| `ctrl_reg[0][8]` | `dbg_ena_output` | 同步到 sensor 時脈後直接放行 FIFO 輸出 |
| `ctrl_reg[1]` / `[2]` | `sw_almost_full_thresh` / `sw_almost_empty_thresh` | 軟體門檻 |
| `ctrl_reg[3]` | `host_pause_mapping` | 哪些 host 埠收到 pause |
| `ctrl_reg[4][15:0]` | pause quanta | 寫過（值改變過）之後 `o_pause_quanta` 用這個值，否則為 `16'hFFFF` |

#### 門檻與旗標（`i_hif_clk`，[L196–L237](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L196-L237)）

- 門檻 reset 值：almost-full = `FIFO_DEPTH × 3/4`，almost-empty = `FIFO_DEPTH / 4`；`prog_thresh_ena` 上升沿時換成軟體值。
- `buffer_afull = buffer_count >= almost_full_thresh`，`buffer_aempty = buffer_count <= almost_empty_thresh`（各打一拍）。
- `afull_seen`：輸出允許期間第一次到 almost-full 後保持 1，直到 `tx_data_output_ena` 清 0；經 `u_afull_seen_sync` 同步到 sensor 時脈。

#### 預填（[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L146)）

`axis_buffer_tx_tready = (afull_seen_sync & i_axis_tready) || dbg_ena_output_sync`：FIFO 第一次填到 almost-full 之前不讀出（預填），之後依 sensor 端 `tready` 讀出；debug 位元可直接放行。

#### Pause 遲滯（[L258–L276](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L258-L276)）

`pause_ena` 時：`buffer_afull` → `pause = 1`；`buffer_aempty` → `pause = 0`；介於兩門檻之間保持原值。`o_eth_pause = pause` 送到 `host_pause_mapping` 為 1 的 host 埠，`o_stx_is_ready = !pause` 回給 `rx_parser`。

#### 統計（[L278–L325](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L278-L325)）

| 狀態暫存器 | 內容 |
|---|---|
| `stat_reg[0]` | `high_watermark`：輸出允許後 `buffer_count` 的最大值 |
| `stat_reg[1]` | `low_watermark`：`afull_seen` 之後的最小值；計數歸 0 時重設為全 1 |
| `stat_reg[2]` | `{saw_overflow, saw_underflow}`：`afull_seen` 之後計數到達 `FIFO_DEPTH-1` / 0 |

另有 `second_cnt`：APB 時脈下每 `HALF_SECOND` 拍翻轉一次 `heartbeat`。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_axis_tx_buffer` | `buffer_count` |
| → | `u_afull_seen_sync` | `afull_seen` |
| → | `其他（輸出埠）` | `o_stx_is_ready` |
| → | `u_sensor_tx_data_regs` | `stat_reg` |

### 原始碼

**宣告**

```systemverilog
L65   logic [31:0]                    ctrl_reg [N_CTRL_REG];
L66   logic [31:0]                    stat_reg [N_STAT_REG];
L67   logic                           buffer_aempty;
L68   logic                           buffer_afull;
L69   logic [FIFO_DEPTH_W-1:0]        buffer_count;
L70   logic                           aempty_seen;
L71   logic                           afull_seen;
L72   logic                           afull_seen_sync;
L73   logic                           tx_data_output_ena;
L74   logic                           pause;
L75   logic                           pause_ena;
L76   logic                           prog_thresh_ena;
L77   logic [FIFO_DEPTH_W-1:0]        almost_full_thresh;
L78   logic [FIFO_DEPTH_W-1:0]        almost_empty_thresh;
L79   logic [FIFO_DEPTH_W-1:0]        sw_almost_full_thresh;
L80   logic [FIFO_DEPTH_W-1:0]        sw_almost_empty_thresh;
L81   logic [25:0]                    second_cnt;
L82   logic                           heartbeat;
L83   logic                           axis_buffer_tx_tready;
L84   logic                           axis_buffer_tvalid;
L85   logic                           prog_thresh_ena_reg;
L86   logic [FIFO_DEPTH_W-1:0]        high_watermark;
L87   logic [FIFO_DEPTH_W-1:0]        low_watermark;
L88   logic                           saw_overflow;
L89   logic                           saw_underflow;
L90   logic                           is_quanta_overwrite;
L91   logic [NUM_HOSTS-1:0]           host_pause_mapping;
L92   logic                           dbg_ena_output_sync;
L93   logic                           dbg_ena_output;
L94   logic                           stat_rst;
L338  logic [15:0] quanta_reg;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv)）

```systemverilog
L100  always_ff @(posedge i_apb_clk) begin
L101    if (i_apb_rst) begin
L102      second_cnt                            <= 26'b0;
L103      heartbeat                             <= 1'b0;
L104    end
L105    else begin
L106      if (second_cnt == HALF_SECOND) begin
L107        second_cnt                          <= 26'b0;
L108        heartbeat                           <= ~heartbeat;
L109      end
L110      else begin
L111        second_cnt                          <= second_cnt + 1'b1;
L112      end
L113    end
L114  end

L146  assign axis_buffer_tx_tready = (afull_seen_sync & i_axis_tready) || dbg_ena_output_sync;

L147  assign o_axis_tvalid         = afull_seen_sync & axis_buffer_tvalid;

L184  assign tx_data_output_ena     = ctrl_reg[0][0];

L185  assign pause_ena              = ctrl_reg[0][1];

L186  assign prog_thresh_ena        = ctrl_reg[0][2];

L187  assign stat_rst               = ctrl_reg[0][4];

L188  assign dbg_ena_output         = ctrl_reg[0][8];

L189  assign sw_almost_full_thresh  = ctrl_reg[1];

L190  assign sw_almost_empty_thresh = ctrl_reg[2];

L191  assign host_pause_mapping     = ctrl_reg[3];

L192  assign o_pause_quanta         = is_quanta_overwrite ? ctrl_reg[4][15:0] : 16'hFFFF;

L194  assign stat_reg[0]            = high_watermark;

L195  assign stat_reg[1]            = low_watermark;

L196  assign stat_reg[2]            = {saw_overflow, saw_underflow};

L201  always_ff @(posedge i_hif_clk) begin
L202    if (i_hif_rst) begin
L203      almost_full_thresh          <= (FIFO_DEPTH-(FIFO_DEPTH/4));
L204      almost_empty_thresh         <= (FIFO_DEPTH/4);
L205      buffer_aempty               <= 0;
L206      buffer_afull                <= 0;
L207      prog_thresh_ena_reg         <= 0;
L208    end
L209    else begin
L210      prog_thresh_ena_reg           <= prog_thresh_ena;
L211      if (prog_thresh_ena && !prog_thresh_ena_reg) begin
L212        almost_full_thresh          <= sw_almost_full_thresh;
L213        almost_empty_thresh         <= sw_almost_empty_thresh;
L214      end
L215  
L216      if (buffer_count >= almost_full_thresh) begin
L217        buffer_afull                <= 1;
L218      end
L219      else begin
L220        buffer_afull                <= 0;
L221      end
L222  
L223      if (buffer_count <= almost_empty_thresh) begin
L224        buffer_aempty               <= 1;
L225      end
L226      else begin
L227        buffer_aempty               <= 0;
L228      end
L229    end
L230  end

L234  always_ff @(posedge i_hif_clk) begin
L235    if (i_hif_rst) begin
L236      aempty_seen                       <= 0;
L237      afull_seen                        <= 0;
L238    end
L239    else begin
L240      if (tx_data_output_ena) begin
L241        if (!buffer_aempty) begin
L242          aempty_seen                   <= 1'b1;
L243        end
L244  
L245        if (buffer_afull) begin
L246          afull_seen                    <= 1'b1;
L247        end
L248  
L249      end
L250      else begin
L251        aempty_seen                     <= 0;
L252        afull_seen                      <= 0;
L253      end
L254    end
L255  end

L259  always_ff @(posedge i_hif_clk) begin
L260    if (i_hif_rst) begin
L261      pause                             <= 0;
L262    end
L263    else begin
L264      if (pause_ena) begin
L265        if (buffer_afull) begin
L266          pause                         <= 1'b1;
L267        end
L268        else if (buffer_aempty) begin
L269          pause                         <= 1'b0;
L270        end
L271      end
L272      else begin
L273        pause                           <= 0;
L274      end
L275    end
L276  end

L278  assign o_eth_pause = {NUM_HOSTS{pause}} & host_pause_mapping;

L279  assign o_stx_is_ready = !pause;

L283  always_ff @(posedge i_hif_clk) begin
L284    if (i_hif_rst) begin
L285      high_watermark                    <= 0;
L286      low_watermark                     <= '1;
L287      saw_overflow                      <= 0;
L288      saw_underflow                     <= 0;
L289    end
L290    else begin
L291      if (stat_rst) begin
L292        high_watermark                  <= '0;
L293        low_watermark                   <= '1;
L294        saw_overflow                    <= 0;
L295        saw_underflow                   <= 0;
L296      end
L297      else if (tx_data_output_ena) begin
L298        saw_overflow                    <= saw_overflow || (afull_seen & buffer_count == FIFO_DEPTH-1);
L299        //Logic in the buffer module will prevent reads when FIFO is empty so signal underflow if buffer hits 0 and output is enabled.
L300        saw_underflow                   <= saw_underflow || (afull_seen & buffer_count == 0);
L301  
L302        //Track how high the buffer count gets after output is enabled.
L303        if (buffer_count > high_watermark) begin
L304          high_watermark                <= buffer_count;
L305        end
L306  
L307        //Lowest buffer count is tracked after data starts being read from FIFO. This occurs after almost full is reached for the first time.
L308        //If the buffer goes empty, then reset low watermark to highest value to indicate overflow.
L309        if (afull_seen) begin
L310          if (buffer_count == 0) begin
L311            low_watermark               <= '1;
L312          end
L313          else if (buffer_count < low_watermark) begin
L314            low_watermark               <= buffer_count;
L315          end
L316        end
L317  
L318      end
L319      else begin
L320        high_watermark                  <= 0;
L321        low_watermark                   <= '1;
L322        saw_overflow                    <= 0;
L323        saw_underflow                   <= 0;
L324      end
L325    end
L326  end

L339  always_ff @(posedge i_hif_clk) begin
L340    if (i_hif_rst) begin
L341      is_quanta_overwrite <= 1'b0;
L342      quanta_reg          <= ctrl_reg[4][15:0];
L343    end
L344    else begin
L345      quanta_reg <= ctrl_reg[4][15:0];
L346      if (ctrl_reg[4][15:0] != quanta_reg) begin
L347        is_quanta_overwrite <= 1'b1;
L348      end
L349    end
L350  end
```

行號連結：[L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L100-L114)、[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L146-L146)、[L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L147-L147)、[L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L184-L184)、[L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L185-L185)、[L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L186-L186)、[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L187-L187)、[L188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L188-L188)、[L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L189-L189)、[L190](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L190-L190)、[L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L191-L191)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L192-L192)、[L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L194-L194)、[L195](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L195-L195)、[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L196-L196)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L201-L230)、[L234](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L234-L255)、[L259](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L259-L276)、[L278](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L278-L278)、[L279](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L279-L279)、[L283](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L283-L326)、[L339](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L339-L350)

</details>
