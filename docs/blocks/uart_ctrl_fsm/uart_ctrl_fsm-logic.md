# `uart_ctrl_fsm`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`uart_ctrl_fsm`](README.md)。

## 概要

UART 的暫存器介面與 FIFO 管理。資料寬度設定 `data_width_sel`（00 / 01 / 10 / 11）轉成實際位元數 8 / 7 / 6 / 5 給核心。資料暫存器（APB 位址 0x40 / 0x44 / 0x48）：寫 0x40 把一個 byte 推進 TX FIFO（讀它可知 TX FIFO 是否滿）；讀 0x44 從 RX FIFO 取出一個 byte（FIFO 空時不取）；讀 0x48 得到最後一次讀出的 RX byte（`last_rx_byte`，不會從 FIFO 取）；其他位址讀到 `0xDEADBEEF`。APB 回應延遲兩拍（`data_pready_reg`）。狀態旗標都是 sticky：TX FIFO 空 / 幾乎滿 / 幾乎空、RX 同位元錯、frame 錯、glitch 錯、TX / RX 溢位，一旦發生就保持，直到軟體寫對應的清除位元（FIFO reset 也會清除 FIFO 相關的旗標）。`rx_fifo_level` 自己追蹤 RX FIFO 筆數（寫加一、讀減一）。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `rx_fifo` | `rx_fifo_aempty_hw`、`rx_fifo_afull_hw`、`rx_fifo_dout`、`rx_fifo_dval` |
| ← | `uart_core` | `rx_frame_error`、`rx_glitch_error`、`rx_parity_error` |
| ← | `tx_fifo` | `tx_fifo_aempty_hw`、`tx_fifo_afull_hw` |
| → | `uart_core` | `data_width_actual` |
| → | `rx_fifo` | `rx_fifo_rd` |

### 原始碼

**宣告**

```systemverilog
L50   logic [31:0] ctrl_reg [5];
L51   logic [31:0] stat_reg [2];
L54   logic        isCtrlAddr;
L61   logic clk;
L102  logic        uart_enable;
L103  logic        tx_enable;
L104  logic        rx_enable;
L105  logic        loopback_en;
L106  logic [15:0] baud_div;
L107  logic        tx_fifo_reset;
L108  logic        rx_fifo_reset;
L111  logic        tx_fifo_full;
L112  logic        tx_fifo_empty, tx_fifo_empty_sticky;
L113  logic        rx_fifo_full;
L114  logic        rx_fifo_empty, rx_fifo_not_empty;
L115  logic        last_rx_clear;
L128  logic [1:0] parity_mode;
L132  logic [1:0] stop_bits_mode;
L136  logic flow_control_en;   // Enable flow control functionality
L140  logic [7:0] rx_afull_threshold;   // RX almost full threshold (0-255)
L141  logic [7:0] rx_aempty_threshold;  // RX almost empty threshold (0-255)
L142  logic [7:0] tx_afull_threshold;   // TX almost full threshold (0-255)
L143  logic [7:0] tx_aempty_threshold;  // TX almost empty threshold (0-255)
L144  logic [7:0] rx_afull_reg;         // RX almost full register value
L145  logic [7:0] rx_aempty_reg;        // RX almost empty register value
L146  logic [7:0] tx_afull_reg;         // TX almost full register value
L147  logic [7:0] tx_aempty_reg;        // TX almost empty register value
L163  logic [1:0] data_width_sel;
L164  logic [3:0] data_width_actual;
L177  logic tx_empty_int_en, tx_afull_int_en, tx_aempty_int_en, rx_not_empty_int_en, rx_glitch_error_int_en;
L181  logic tx_empty_int_status, tx_afull_int_status, tx_aempty_int_status, rx_glitch_error_int_status;
L182  logic rx_not_empty_int_status;
L185  logic tx_overflow, tx_overflow_sticky;
L186  logic rx_overflow, rx_overflow_sticky;
L187  logic rx_parity_error, rx_parity_error_sticky;
L188  logic rx_frame_error, rx_frame_error_sticky;
L189  logic rx_glitch_error, rx_glitch_error_sticky;
L192  logic uart_tx_busy, uart_rx_busy;
L195  logic [7:0]  last_rx_byte;
L196  logic        last_rx_valid;
L207  logic [3:0] glitch_window_width;
L208  logic [3:0] glitch_start_bit_majority;
L209  logic [3:0] glitch_data_bit_majority;
L210  logic       glitch_filter_en;
L244  logic [7:0] tx_fifo_din;
L245  logic       tx_fifo_wr;
L246  logic       tx_fifo_wr_safe;  // Safe write (prevents overflow)
L247  logic [7:0] tx_fifo_dout;
L248  logic       tx_fifo_rd;
L249  logic       tx_fifo_rd_reg;
L250  logic       tx_fifo_dval;
L251  logic       tx_fifo_afull, tx_fifo_afull_sticky;     // Programmable almost full
L252  logic       tx_fifo_aempty, tx_fifo_aempty_sticky;    // Programmable almost empty
L253  logic       tx_fifo_afull_hw;  // Hardware almost full (from FIFO)
L254  logic       tx_fifo_aempty_hw; // Hardware almost empty (from FIFO)
L255  logic [8:0] tx_fifo_level;     // Current FIFO level (0 to FIFO_DEPTH)
L300  logic [7:0] rx_fifo_din;
L301  logic       rx_fifo_wr;
L302  logic       rx_fifo_wr_safe;  // Safe write (prevents overflow)
L303  logic [7:0] rx_fifo_dout;
L304  logic       rx_fifo_rd;
L305  logic       rx_fifo_dval;
L306  logic       rx_fifo_afull;     // Programmable almost full
L307  logic       rx_fifo_aempty;    // Programmable almost empty
L308  logic       rx_fifo_afull_hw;  // Hardware almost full (from FIFO)
L309  logic       rx_fifo_aempty_hw; // Hardware almost empty (from FIFO)
L310  logic [8:0] rx_fifo_level;     // Current FIFO level (0 to FIFO_DEPTH)
L357  logic [7:0] uart_tx_data;
L358  logic       uart_tx_valid;
L359  logic       uart_tx_ready;
L360  logic [7:0] uart_rx_data;
L361  logic       uart_rx_valid;
L362  logic       uart_rx_ready;
L400  logic cts_ok;
L420  logic clear_tx_fifo_empty_sticky;
L421  logic clear_tx_fifo_afull_sticky;
L422  logic clear_tx_fifo_aempty_sticky;
L423  logic clear_rx_parity_error_sticky;
L424  logic clear_rx_frame_error_sticky;
L425  logic clear_tx_overflow_sticky;
L426  logic clear_rx_overflow_sticky;
L427  logic clear_rx_glitch_error_sticky;
L495  logic [4:0] uart_int_status_pulse;
L516  logic rx_almost_full;
L521  logic [31:0] data_read_data;
L522  logic        tx_fifo_wr_reg;
L523  logic        rx_fifo_rd_reg;
L524  logic        data_pready;
L525  logic [1:0]  data_pready_reg;
L526  logic        apb_data_active_reg;
L527  logic        apb_data_edge;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv)）

```systemverilog
L62   assign clk = i_aclk;

L84   assign isCtrlAddr = !i_apb_m2s.paddr[8];

L87   assign ctrl_apb_m2s.psel    = (isCtrlAddr && i_apb_m2s.psel);

L88   assign ctrl_apb_m2s.penable = i_apb_m2s.penable;

L89   assign ctrl_apb_m2s.paddr   = i_apb_m2s.paddr;

L90   assign ctrl_apb_m2s.pwdata  = i_apb_m2s.pwdata;

L91   assign ctrl_apb_m2s.pwrite  = i_apb_m2s.pwrite;

L93   assign data_apb_m2s.psel    = (!isCtrlAddr && i_apb_m2s.psel);

L94   assign data_apb_m2s.penable = i_apb_m2s.penable;

L95   assign data_apb_m2s.paddr   = {24'h0, i_apb_m2s.paddr[7:0]};

L96   assign data_apb_m2s.pwdata  = i_apb_m2s.pwdata;

L97   assign data_apb_m2s.pwrite  = i_apb_m2s.pwrite;

L99   assign o_apb_s2m = (isCtrlAddr) ? ctrl_apb_s2m : data_apb_s2m;

L118  assign uart_enable    = ctrl_reg[0][0] | uart_enable_override;

L119  assign tx_enable      = ctrl_reg[0][1] | uart_enable_override;

L120  assign rx_enable      = ctrl_reg[0][2] | uart_enable_override;

L121  assign loopback_en    = ctrl_reg[0][3];

L122  assign tx_fifo_reset  = ctrl_reg[0][8];

L123  assign rx_fifo_reset  = ctrl_reg[0][9];

L124  assign last_rx_clear  = ctrl_reg[0][10];

L125  assign baud_div       = ctrl_reg[1][15:0];

L129  assign parity_mode = ctrl_reg[0][7:6];

L133  assign stop_bits_mode = ctrl_reg[0][13:12];

L137  assign flow_control_en = ctrl_reg[0][14];

L150  assign rx_afull_reg   = ctrl_reg[0][23:16];

L151  assign rx_aempty_reg  = ctrl_reg[0][31:24];

L152  assign tx_afull_reg   = ctrl_reg[1][23:16];

L153  assign tx_aempty_reg  = ctrl_reg[1][31:24];

L157  assign rx_afull_threshold  = (rx_afull_reg == 8'h00)  ? 8'd252 : rx_afull_reg;

L158  assign rx_aempty_threshold = (rx_aempty_reg == 8'h00) ? 8'd4   : rx_aempty_reg;

L159  assign tx_afull_threshold  = (tx_afull_reg == 8'h00)  ? 8'd252 : tx_afull_reg;

L160  assign tx_aempty_threshold = (tx_aempty_reg == 8'h00) ? 8'd4   : tx_aempty_reg;

L165  assign data_width_sel = ctrl_reg[0][5:4];

L167  always_comb begin
L168      case (data_width_sel)
L169          2'b00: data_width_actual = 4'd8; // Default: 8 bits
L170          2'b01: data_width_actual = 4'd7; // 7 bits
L171          2'b10: data_width_actual = 4'd6; // 6 bits
L172          2'b11: data_width_actual = 4'd5; // 5 bits
L173      endcase
L174  end

L200  assign tx_empty_int_en        = ctrl_reg[2][0];

L201  assign tx_afull_int_en        = ctrl_reg[2][1];

L202  assign tx_aempty_int_en       = ctrl_reg[2][2];

L203  assign rx_not_empty_int_en    = ctrl_reg[2][3];

L204  assign rx_glitch_error_int_en = ctrl_reg[2][4];

L213  assign glitch_window_width        = ctrl_reg[4][3:0];

L214  assign glitch_start_bit_majority  = ctrl_reg[4][7:4];

L215  assign glitch_data_bit_majority   = ctrl_reg[4][11:8];

L216  assign glitch_filter_en           = ctrl_reg[4][16];

L220  assign stat_reg[0][0]     = uart_tx_busy;

L221  assign stat_reg[0][1]     = uart_rx_busy;

L222  assign stat_reg[0][2]     = tx_fifo_full;

L223  assign stat_reg[0][3]     = tx_fifo_empty;

L224  assign stat_reg[0][4]     = rx_fifo_full;

L225  assign stat_reg[0][5]     = rx_fifo_not_empty;

L226  assign stat_reg[0][6]     = rx_parity_error_sticky;

L227  assign stat_reg[0][7]     = rx_frame_error_sticky;

L228  assign stat_reg[0][8]     = tx_overflow_sticky;

L229  assign stat_reg[0][9]     = rx_overflow_sticky;

L230  assign stat_reg[0][10]    = last_rx_valid;

L231  assign stat_reg[0][11]    = uart_cts;  // CTS input status (read-only)

L232  assign stat_reg[0][12]    = uart_rts;  // RTS output status (read-only)

L233  assign stat_reg[0][13]    = rx_glitch_error_sticky;

L234  assign stat_reg[0][31:14] = '0;

L236  assign stat_reg[1][0]    = tx_empty_int_status;

L237  assign stat_reg[1][1]    = tx_afull_int_status;

L238  assign stat_reg[1][2]    = tx_aempty_int_status;

L239  assign stat_reg[1][3]    = rx_not_empty_int_status;

L240  assign stat_reg[1][4]    = rx_glitch_error_int_status;

L241  assign stat_reg[1][31:5] = '0; // Reserved for future use

L281  always_ff @(posedge clk) begin
L282    if (i_arst || tx_fifo_reset) begin
L283      tx_fifo_level <= 0;
L284    end
L285    else begin
L286      case ({tx_fifo_wr_safe, tx_fifo_rd})
L287        2'b01: tx_fifo_level <= tx_fifo_level - 1;  // Read only
L288        2'b10: tx_fifo_level <= tx_fifo_level + 1;  // Write only
L289        2'b11: tx_fifo_level <= tx_fifo_level;      // Read and write
L290        2'b00: tx_fifo_level <= tx_fifo_level;      // No operation
L291      endcase
L292    end
L293  end

L296  assign tx_fifo_afull  = (tx_fifo_level >= tx_afull_threshold);

L297  assign tx_fifo_aempty = (tx_fifo_level <= tx_aempty_threshold);

L336  always_ff @(posedge clk) begin
L337    if (i_arst || rx_fifo_reset) begin
L338      rx_fifo_level <= 0;
L339    end
L340    else begin
L341      case ({rx_fifo_wr_safe, rx_fifo_rd})
L342        2'b01: rx_fifo_level <= rx_fifo_level - 1;  // Read only
L343        2'b10: rx_fifo_level <= rx_fifo_level + 1;  // Write only
L344        2'b11: rx_fifo_level <= rx_fifo_level;      // Read and write
L345        2'b00: rx_fifo_level <= rx_fifo_level;      // No operation
L346      endcase
L347    end
L348  end

L351  assign rx_fifo_afull  = (rx_fifo_level >= rx_afull_threshold);

L352  assign rx_fifo_aempty = (rx_fifo_level <= rx_aempty_threshold);

L354  assign rx_fifo_not_empty = !rx_fifo_empty;

L401  assign cts_ok = flow_control_en ? !uart_cts : 1'b1;

L402  assign uart_tx_data = tx_fifo_dout;

L403  assign uart_tx_valid = tx_fifo_dval && cts_ok;  // Gate transmission by CTS

L404  assign tx_fifo_rd = uart_tx_ready && !tx_fifo_empty && !tx_fifo_rd_reg && cts_ok;

L407  assign tx_overflow = tx_fifo_wr && tx_fifo_full; // Attempted write to full FIFO

L408  assign rx_overflow = rx_fifo_wr && rx_fifo_full; // Attempted write to full FIFO

L409  assign tx_fifo_wr_safe = tx_fifo_wr && !tx_fifo_full;  // Only write when not full

L410  assign rx_fifo_wr_safe = rx_fifo_wr && !rx_fifo_full;  // Only write when not full

L413  assign rx_fifo_din = uart_rx_data;

L414  assign rx_fifo_wr = uart_rx_valid;  // Always attempt write, but safe logic prevents overflow

L415  assign uart_rx_ready = rx_fifo_wr_safe;

L430  assign clear_tx_fifo_empty_sticky   = ctrl_reg[3][0];

L431  assign clear_tx_fifo_afull_sticky   = ctrl_reg[3][1];

L432  assign clear_tx_fifo_aempty_sticky  = ctrl_reg[3][2];

L433  assign clear_rx_parity_error_sticky = ctrl_reg[3][3];

L434  assign clear_rx_frame_error_sticky  = ctrl_reg[3][4];

L435  assign clear_tx_overflow_sticky     = ctrl_reg[3][5];

L436  assign clear_rx_overflow_sticky     = ctrl_reg[3][6];

L437  assign clear_rx_glitch_error_sticky = ctrl_reg[3][7];

L440  always_ff @(posedge clk) begin
L441    if (i_arst) begin
L442      tx_fifo_empty_sticky     <= 1'b0;
L443      tx_fifo_afull_sticky     <= 1'b0;
L444      tx_fifo_aempty_sticky    <= 1'b0;
L445      rx_parity_error_sticky   <= 1'b0;
L446      rx_frame_error_sticky    <= 1'b0;
L447      tx_overflow_sticky       <= 1'b0;
L448      rx_overflow_sticky       <= 1'b0;
L449      rx_glitch_error_sticky   <= 1'b0;
L450    end
L451    else begin
L452      if (tx_fifo_empty)
L453        tx_fifo_empty_sticky <= 1'b1;
L454      else if (clear_tx_fifo_empty_sticky || tx_fifo_reset)
L455        tx_fifo_empty_sticky <= 1'b0;
L456      if (tx_fifo_afull)
L457        tx_fifo_afull_sticky <= 1'b1;
L458      else if (clear_tx_fifo_afull_sticky || tx_fifo_reset)
L459        tx_fifo_afull_sticky <= 1'b0;
L460      if (tx_fifo_aempty)
L461        tx_fifo_aempty_sticky <= 1'b1;
L462      else if (clear_tx_fifo_aempty_sticky || tx_fifo_reset)
L463        tx_fifo_aempty_sticky <= 1'b0;
L464      if (rx_parity_error)
L465        rx_parity_error_sticky <= 1'b1;
L466      else if (clear_rx_parity_error_sticky)
L467        rx_parity_error_sticky <= 1'b0;
L468      if (rx_frame_error)
L469        rx_frame_error_sticky <= 1'b1;
L470      else if (clear_rx_frame_error_sticky)
L471        rx_frame_error_sticky <= 1'b0;
L472      if (tx_overflow)
L473        tx_overflow_sticky <= 1'b1;
L474      else if (clear_tx_overflow_sticky || tx_fifo_reset)
L475        tx_overflow_sticky <= 1'b0;
L476      if (rx_overflow)
L477        rx_overflow_sticky <= 1'b1;
L478      else if (clear_rx_overflow_sticky || rx_fifo_reset)
L479        rx_overflow_sticky <= 1'b0;
L480      if (rx_glitch_error)
L481        rx_glitch_error_sticky <= 1'b1;
L482      else if (clear_rx_glitch_error_sticky)
L483        rx_glitch_error_sticky <= 1'b0;
L484    end
L485  end

L488  assign tx_empty_int_status         = tx_fifo_empty_sticky     & tx_empty_int_en        ;

L489  assign tx_afull_int_status         = tx_fifo_afull_sticky     & tx_afull_int_en        ;

L490  assign tx_aempty_int_status        = tx_fifo_aempty_sticky    & tx_aempty_int_en       ;

L491  assign rx_not_empty_int_status     = rx_fifo_not_empty        & rx_not_empty_int_en    ;

L492  assign rx_glitch_error_int_status  = rx_glitch_error_sticky   & rx_glitch_error_int_en ;

L507  assign uart_interrupt = |uart_int_status_pulse;

L517  assign rx_almost_full = (rx_fifo_level >= rx_afull_threshold);

L518  assign uart_rts = flow_control_en ? rx_almost_full || !(rx_enable && uart_enable) : !(rx_enable && uart_enable);

L530  always_ff @(posedge clk) begin
L531    if (i_arst) begin
L532      apb_data_active_reg <= 1'b0;
L533    end
L534    else begin
L535      apb_data_active_reg <= (data_apb_m2s.psel && data_apb_m2s.penable);
L536    end
L537  end

L540  always_ff @(posedge clk) begin
L541    if (i_arst) begin
L542      last_rx_byte  <= 8'h00;
L543      last_rx_valid <= 1'b0;
L544    end
L545    else begin
L546      // Clear last RX valid if clear bit is set
L547      if (last_rx_clear) begin
L548        last_rx_valid <= 1'b0;
L549        last_rx_byte  <= 8'h00;
L550      // Capture the byte whenever we successfully read from RX FIFO
L551      end
L552      else if (rx_fifo_dval) begin
L553        last_rx_byte  <= rx_fifo_dout;
L554        last_rx_valid <= 1'b1;
L555      end
L556    end
L557  end

L559  assign apb_data_edge = (data_apb_m2s.psel && data_apb_m2s.penable) && !apb_data_active_reg;

L561  always_ff @(posedge clk) begin
L562    if (i_arst) begin
L563      data_read_data  <= 32'h0;
L564      tx_fifo_wr_reg  <= 1'b0;
L565      rx_fifo_rd_reg  <= 1'b0;
L566      data_pready_reg <= 'b0;
L567      data_pready     <= 1'b0;
L568      tx_fifo_rd_reg  <= 1'b0;
L569    end
L570    else begin
L571      data_read_data  <= 32'h0;
L572      tx_fifo_wr_reg  <= 1'b0;
L573      rx_fifo_rd_reg  <= 1'b0;
L574      data_pready_reg <= 'b0;
L575      data_pready     <= 1'b0;
L576      tx_fifo_rd_reg  <= tx_fifo_rd;
L577  
L578      if (data_apb_m2s.psel && data_apb_m2s.penable) begin
L579        data_pready     <= data_pready_reg[1];
L580        data_pready_reg <= {data_pready_reg[0], 1'b1};
L581        case (data_apb_m2s.paddr[7:0])
L582          8'h40: begin // TX Data register
L583            if (data_apb_m2s.pwrite && apb_data_edge) begin
L584              tx_fifo_wr_reg <= 1'b1;  // Always set on write, overflow detection will handle full case
L585            end
L586            else if (!data_apb_m2s.pwrite) begin
L587              data_read_data <= {24'h0, tx_fifo_full ? 8'hFF : 8'h00};
L588            end
L589          end
L590          8'h44: begin // RX Data register
L591            if (!data_apb_m2s.pwrite && !rx_fifo_empty && apb_data_edge) begin
L592              rx_fifo_rd_reg <= 1'b1;
L593            end
L594            else if (!data_apb_m2s.pwrite) begin
L595              data_read_data <= {24'h0, rx_fifo_dout};
L596            end
L597          end
L598          8'h48: begin // Last RX Data register (read-only)
L599            if (!data_apb_m2s.pwrite) begin
L600              data_read_data <= last_rx_valid ? {24'h0, last_rx_byte} : 32'h0;
L601            end
L602          end
L603          default: begin
L604            if (!data_apb_m2s.pwrite) begin
L605              data_read_data <= 32'hDEADBEEF;
L606            end
L607          end
L608        endcase
L609      end
L610    end
L611  end
```

（只列前 300 行，其餘見原始檔。）

行號連結：[L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L62-L62)、[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L84-L84)、[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L87-L87)、[L88](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L88-L88)、[L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L89-L89)、[L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L90-L90)、[L91](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L91-L91)、[L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L93-L93)、[L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L94-L94)、[L95](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L95-L95)、[L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L96-L96)、[L97](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L97-L97)、[L99](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L99-L99)、[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L118-L118)、[L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L119-L119)、[L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L120-L120)、[L121](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L121-L121)、[L122](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L122-L122)、[L123](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L123-L123)、[L124](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L124-L124)、[L125](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L125-L125)、[L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L129-L129)、[L133](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L133-L133)、[L137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L137-L137)、[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L150-L150)、[L151](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L151-L151)、[L152](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L152-L152)、[L153](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L153-L153)、[L157](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L157-L157)、[L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L158-L158)、[L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L159-L159)、[L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L160-L160)、[L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L165-L165)、[L167](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L167-L174)、[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L200-L200)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L201-L201)、[L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L202-L202)、[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L203-L203)、[L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L204-L204)、[L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L213-L213)

</details>
