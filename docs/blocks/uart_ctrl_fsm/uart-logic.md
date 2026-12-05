# `uart`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](README.md) › [`uart`](uart.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](uart-logic.svg)](uart-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `baud_div`、`data_width`、`glitch_data_bit_majority`、`glitch_filter_en`、`glitch_start_bit_majority`、`glitch_window_width`、`loopback_en`、`parity_mode`、`rts_n`、`rx_en` …（共 15） |
| → | `其他（輸出埠）` | `glitch_error`、`rx_data`、`rx_frame_error`、`rx_parity_error`、`rx_valid`、`uart_tx` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv)）：

```systemverilog
L67   always_ff @(posedge clk) begin
L68     if (rst) begin
L69       baud_counter <= 0;
L70       baud_tick    <= 0;
L71     end
L72     else begin
L73       if (baud_counter >= baud_div) begin
L74         baud_counter <= 0;
L75         baud_tick    <= 1;
L76       end
L77       else begin
L78         baud_counter <= baud_counter + 1;
L79         baud_tick    <= 0;
L80       end
L81     end
L82   end

L149  always_ff @(posedge clk) begin
L150    if (rst) begin
L151      tx_state           <= TX_IDLE;
L152      tx_oversample_cnt  <= 0;
L153      tx_bit_cnt         <= 0;
L154      tx_shift_reg       <= 0;
L155      tx_reg             <= 1; // Idle high
L156      tx_parity_bit      <= '0;
L157      tx_stop_bit_cycles <= '0;
L158    end
L159    else if (tx_en) begin
L160      case (tx_state)
L161        TX_IDLE: begin
L162          tx_reg <= 1;
L163          if (tx_valid) begin
L164            // Mask input data based on data width
L165            case (data_width)
L166                4'd5: tx_shift_reg <= {3'b000, tx_data[4:0]};
L167                4'd6: tx_shift_reg <= {2'b00, tx_data[5:0]};
L168                4'd7: tx_shift_reg <= {1'b0, tx_data[6:0]};
L169                4'd8: tx_shift_reg <= tx_data[7:0];
L170                default: tx_shift_reg <= tx_data[7:0];
L171            endcase
L172            // Calculate parity bit for transmission
L173            tx_parity_bit <= calc_parity(tx_data, data_width, parity_mode);
L174            // Calculate stop bit cycles for this transmission
L175            tx_stop_bit_cycles <= calc_stop_bit_cycles(stop_bits_mode);
L176            tx_state          <= TX_START;
L177            tx_oversample_cnt <= 0;
L178          end
L179        end
L180  
L181        TX_START: begin
L182          if (baud_tick) begin
L183            tx_reg <= 0; // Start bit
L184            if (tx_oversample_cnt >= OVERSAMPLE - 1) begin
L185              tx_oversample_cnt <= 0;
L186              tx_state          <= TX_DATA;
L187              tx_bit_cnt        <= 0;
L188            end
L189            else begin
L190              tx_oversample_cnt <= tx_oversample_cnt + 1;
L191            end
L192          end
L193        end
L194  
L195        TX_DATA: begin
L196          if (baud_tick) begin
L197            tx_reg <= tx_shift_reg[0];
L198            if (tx_oversample_cnt >= OVERSAMPLE - 1) begin
L199              tx_oversample_cnt <= 0;
L200              tx_shift_reg      <= tx_shift_reg >> 1;
L201              if (tx_bit_cnt >= data_width - 1) begin
L202                // Check if parity is enabled
L203                if (parity_mode != 2'b00) begin
L204                  tx_state <= TX_PARITY;
L205                end
L206                else begin
L207                  tx_state <= TX_STOP;
L208                end
L209              end
L210              else begin
L211                tx_bit_cnt <= tx_bit_cnt + 1;
L212              end
L213            end
L214            else begin
L215              tx_oversample_cnt <= tx_oversample_cnt + 1;
L216            end
L217          end
L218        end
L219  
L220        TX_PARITY: begin
L221            if (baud_tick) begin
L222                tx_reg <= tx_parity_bit;
L223                if (tx_oversample_cnt >= OVERSAMPLE - 1) begin
L224                    tx_oversample_cnt <= 0;
L225                    tx_state <= TX_STOP;
L226                end else begin
L227                    tx_oversample_cnt <= tx_oversample_cnt + 1;
L228                end
L229            end
L230        end
L231  
L232        TX_STOP: begin
L233          if (baud_tick) begin
L234            tx_reg <= 1; // Stop bit
L235            if (tx_oversample_cnt >= tx_stop_bit_cycles  - 1) begin
L236              tx_oversample_cnt <= 0;
L237              tx_state          <= TX_IDLE;
L238            end
L239            else begin
L240              tx_oversample_cnt <= tx_oversample_cnt + 1;
L241            end
L242          end
L243        end
L244      endcase
L245    end
L246  end

L249  assign uart_tx  = tx_reg;

L285  always_ff @(posedge clk) begin
L286    if (rst) begin
L287      rx_baud_counter <= 0;
L288      rx_baud_tick    <= 0;
L289    end
L290    else if (!rx_en) begin
L291      rx_baud_counter <= 0;
L292      rx_baud_tick    <= 0;
L293    end
L294    else if (rx_start_lock) begin
L295      // Align to start: new frame from IDLE or back-to-back (falling edge at end of RX_STOP)
L296      rx_baud_counter <= 16'd2;             // Compensate for 2-flop rx_sync latency
L297      rx_baud_tick    <= 0;
L298    end
L299    else if (rx_state != RX_IDLE) begin
L300      if (rx_baud_counter >= baud_div) begin
L301        rx_baud_counter <= 0;
L302        rx_baud_tick    <= 1;
L303      end
L304      else begin
L305        rx_baud_counter <= rx_baud_counter + 1;
L306        rx_baud_tick    <= 0;
L307      end
L308    end
L309    else begin
L310      rx_baud_counter <= 0;
L311      rx_baud_tick    <= 0;
L312    end
L313  end
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L67](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L67-L82)、[L149](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L149-L246)、[L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L249-L249)、[L285](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L285-L313)
