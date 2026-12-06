# `uart`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](README.md) › [`uart`](uart.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`uart`](uart.md)。

## 概要

UART 收發核心。鮑率：`baud_counter` 每 `baud_div + 1` 拍產生一個 `baud_tick`，每個位元佔 `OVERSAMPLE` 個 tick（過取樣）。發送（`tx_en`）：TX_IDLE 線路保持 1；有資料（`tx_valid`）時依 `data_width`（5–8 bit）截取資料、算好同位元（`parity_mode`：無 / 奇 / 偶）與停止位長度，依序送 TX_START（0）→ TX_DATA（LSB 先送）→ TX_PARITY（有啟用才送）→ TX_STOP（1，長度依 `stop_bits_mode`）。接收有自己的鮑率計數器：偵測到起始位的下降沿就把計數器對齊（預設 2，補償兩級同步延遲），之後在每個位元中間取樣（可選 glitch filter：在一個視窗內多數決），檢查同位元與停止位，結果輸出 `rx_data` / `rx_valid` 以及 `rx_parity_error`、`rx_frame_error`、`glitch_error`。`loopback_en` 時 TX 直接接回 RX 供自我測試，`rts_n` / `cts` 提供硬體流量控制。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `baud_div`、`data_width`、`glitch_data_bit_majority`、`glitch_filter_en`、`glitch_start_bit_majority`、`glitch_window_width`、`loopback_en`、`parity_mode`、`rts_n`、`rx_en` …（共 15） |
| → | `其他（輸出埠）` | `glitch_error`、`rx_data`、`rx_frame_error`、`rx_parity_error`、`rx_valid`、`uart_tx` |

### 原始碼

**宣告**

```systemverilog
L61   logic rts_n_q, rts_n_q2;
L64   logic [15:0] baud_counter;
L65   logic        baud_tick;
L94   logic [3:0]            tx_oversample_cnt;
L95   logic [2:0]            tx_bit_cnt;
L96   logic [DATA_WIDTH-1:0] tx_shift_reg;
L97   logic                  tx_reg;
L98   logic                  tx_parity_bit;
L99   logic [4:0]            tx_stop_bit_cycles; // Maximum cycles needed for 2 stop bits
L103      logic parity_even;
L122      logic parity_even;
L261  logic [3:0]            rx_oversample_cnt;
L262  logic [2:0]            rx_bit_cnt;
L263  logic [DATA_WIDTH-1:0] rx_shift_reg;
L264  logic [1:0]            rx_sync;
L265  logic                  rx_falling_edge;
L266  logic                  rx_glitch_error;  // Indicates glitch detected (majority vote failed)
L267  logic                  rx_sampled_bit;   // Bit sampled at center of period (for non-glitch mode)
L268  logic                  rx_parity_error_reg;
L269  logic                  rx_frame_error_reg;
L270  logic                  rx_discard_frame;   // Set on bad start/mid-frame glitch; frame not presented at end
L271  logic [4:0]            rx_stop_bit_cycles; // Maximum cycles needed for 2 stop bits
L277  logic [15:0] rx_baud_counter;
L278  logic        rx_baud_tick;
L281  logic rx_start_lock;
L330  logic [3:0]            glitch_window_start, glitch_window_end;
L331  logic [3:0]            glitch_center;
L332  logic [OVERSAMPLE-1:0] rx_sample_buffer;  // Stores samples during window
L333  logic [3:0]            rx_sample_count;   // Number of samples collected
L334  logic [3:0]            rx_ones_count;     // Count of '1' samples
L344  logic rx_sample_point;
L345  logic rx_bit_valid;  // Unified signal: bit is ready and valid
L346  logic rx_bit_value;  // Unified signal: the sampled/voted bit value
L459  logic uart_rx_input;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv)）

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

L248  assign tx_ready = (tx_state == TX_IDLE) && tx_en;

L249  assign uart_tx  = tx_reg;

L282  assign rx_start_lock = (rx_state == RX_IDLE && rx_falling_edge && rts_n_q2 == 1'b0) ||
L283    (rx_state == RX_STOP && rx_oversample_cnt >= rx_stop_bit_cycles - 1 && rx_baud_tick && rx_falling_edge);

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

L337  assign glitch_center = OVERSAMPLE >> 1;

L338  assign glitch_window_start = (glitch_center > glitch_window_width) ?
L339                                (glitch_center - glitch_window_width) : 4'd0;

L340  assign glitch_window_end = (glitch_center + glitch_window_width < OVERSAMPLE) ?
L341                              (glitch_center + glitch_window_width) : (OVERSAMPLE - 1);

L347  assign rx_sample_point = (rx_oversample_cnt == (OVERSAMPLE >> 1)) || // center of start bit, data bit or 1 stop bit
L348                           ((stop_bits_mode == 2'b01) && rx_oversample_cnt == OVERSAMPLE + (OVERSAMPLE>>2)) || // center of 1.5 stop bit
L349                           (rx_oversample_cnt == (OVERSAMPLE + (OVERSAMPLE >> 1))); // center of 2 stop bit

L351  always_comb begin
L352    if (rx_oversample_cnt >= OVERSAMPLE - 1) begin
L353      if (glitch_filter_en && rx_sample_count > 0) begin
L354        // Glitch filter enabled: Use majority voting
L355        if (rx_state == RX_START) begin
L356          // Start bits: use configurable threshold
L357          if (rx_ones_count >= glitch_start_bit_majority) begin
L358            rx_bit_value    = 1'b1;
L359            rx_bit_valid    = 1'b1;
L360            rx_glitch_error = 1'b1;
L361          end
L362          else if (rx_ones_count <= (rx_sample_count - glitch_start_bit_majority)) begin
L363            rx_bit_value    = 1'b0;
L364            rx_bit_valid    = 1'b1;
L365            rx_glitch_error = 1'b0;
L366          end
L367          else begin
L368            // Ambiguous - no clear majority
L369            rx_bit_value    = 1'b0;
L370            rx_bit_valid    = 1'b0;
L371            rx_glitch_error = 1'b1;
L372          end
L373        end
L374        else begin
L375          // Data/Stop bits: use configurable threshold
L376          if (rx_ones_count >= glitch_data_bit_majority) begin
L377            rx_bit_value    = 1'b1;
L378            rx_bit_valid    = 1'b1;
L379            rx_glitch_error = 1'b0;
L380          end
L381          else if (rx_ones_count <= (rx_sample_count - glitch_data_bit_majority)) begin
L382            rx_bit_value    = 1'b0;
L383            rx_bit_valid    = 1'b1;
L384            rx_glitch_error = 1'b0;
L385          end
L386          else begin
L387            // Ambiguous - no clear majority
L388            rx_bit_value    = 1'b0;
L389            rx_bit_valid    = 1'b0;
L390            rx_glitch_error = 1'b1;
L391          end
L392        end
L393      end
L394      else begin
L395        // Glitch filter disabled: Use center-sampled bit
L396        rx_bit_value    = rx_sampled_bit;
L397        rx_bit_valid    = 1'b1;
L398        rx_glitch_error = 1'b0;
L399      end
L400    end
L401    else begin
L402      rx_bit_value    = 1'b1;
L403      rx_bit_valid    = 1'b0;
L404      rx_glitch_error = 1'b0;
L405    end
L406  end

L410  always_ff @(posedge clk) begin
L411    if (rst) begin
L412    rx_sample_buffer <= '0;
L413    rx_sample_count  <= 0;
L414    rx_ones_count    <= 0;
L415    end
L416    else if (rx_en && rx_baud_tick) begin
L417      case (rx_state)
L418        RX_IDLE: begin
L419          // Reset for next reception
L420          rx_sample_buffer <= '0;
L421          rx_sample_count  <= 0;
L422          rx_ones_count    <= 0;
L423        end
L424  
L425        RX_START, RX_DATA, RX_PARITY, RX_STOP: begin
L426          // Collect samples within the configured window
L427          if (glitch_filter_en &&
L428            ((rx_oversample_cnt >= glitch_window_start && rx_oversample_cnt <= glitch_window_end))) begin
L429            // Store sample in buffer and increment counters
L430            rx_sample_buffer[rx_sample_count] <= rx_sync[1];
L431            rx_sample_count                   <= rx_sample_count + 1;
L432            // Increment ones counter if sample is '1'
L433            if (rx_sync[1]) begin
L434              rx_ones_count <= rx_ones_count + 1;
L435            end
L436          end
L437  
L438          // At end of bit period, reset for next bit (or next frame)
L439          if (rx_oversample_cnt == OVERSAMPLE - 1 ||
L440              rx_oversample_cnt == 2*OVERSAMPLE - 1 ||
L441              (stop_bits_mode == 2'b01 && rx_oversample_cnt == OVERSAMPLE + (OVERSAMPLE >> 1) - 1)) begin
L442            rx_sample_buffer <= '0;
L443            rx_sample_count  <= 0;
L444            rx_ones_count    <= 0;
L445          end
L446        end
L447  
L448        default: begin
L449          rx_sample_buffer <= '0;
L450          rx_sample_count  <= 0;
L451          rx_ones_count    <= 0;
L452        end
L453      endcase
L454    end
L455  end

L460  assign uart_rx_input = loopback_en ? tx_reg : uart_rx;

L462  always_ff @(posedge clk) begin
L463    if (rst) begin
L464      rx_sync  <= 2'b11;
L465      rts_n_q  <= 1'b0;  // Default to ready (active low)
L466      rts_n_q2 <= 1'b0;  // Default to ready (active low)
L467    end
L468    else begin
L469      rx_sync  <= {rx_sync[0], uart_rx_input};
L470      rts_n_q  <= rts_n;
L471      rts_n_q2 <= rts_n_q;
L472    end
L473  end
```

（只列前 300 行，其餘見原始檔。）

行號連結：[L67](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L67-L82)、[L149](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L149-L246)、[L248](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L248-L248)、[L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L249-L249)、[L282](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L282-L283)、[L285](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L285-L313)、[L337](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L337-L337)、[L338](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L338-L339)、[L340](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L340-L341)、[L347](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L347-L349)、[L351](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L351-L406)、[L410](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L410-L455)、[L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L460-L460)、[L462](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart.sv#L462-L473)

</details>
