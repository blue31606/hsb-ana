# `tx_stream_buffer`：門檻・預填・pause 遲滯

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › **門檻・預填・pause 遲滯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：afull_seen

緩衝門檻、預填與 pause 遲滯：FIFO 高於門檻時發出 pause 請求，低於下限才解除（`afull_seen`）。

[![門檻・預填・pause 遲滯](tx_stream_buffer-logic.svg)](tx_stream_buffer-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_axis_tx_buffer` | `buffer_count` |
| → | `u_afull_seen_sync` | `afull_seen` |
| → | `其他（輸出埠）` | `o_stx_is_ready` |
| → | `u_sensor_tx_data_regs` | `stat_reg` |

## 宣告

```systemverilog
L66   logic [31:0]                    stat_reg [N_STAT_REG];
L69   logic [FIFO_DEPTH_W-1:0]        buffer_count;
L71   logic                           afull_seen;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv)）：

```systemverilog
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
```

行號連結：[L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L194-L194)、[L195](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L195-L195)、[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L196-L196)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L201-L230)、[L234](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L234-L255)、[L279](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L279-L279)、[L283](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L283-L326)
