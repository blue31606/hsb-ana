# `uart_ctrl_fsm`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](uart_ctrl_fsm-logic.svg)](uart_ctrl_fsm-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `rx_fifo` | `rx_fifo_aempty_hw`、`rx_fifo_afull_hw`、`rx_fifo_dout`、`rx_fifo_dval` |
| ← | `uart_core` | `rx_frame_error`、`rx_glitch_error`、`rx_parity_error` |
| ← | `tx_fifo` | `tx_fifo_aempty_hw`、`tx_fifo_afull_hw` |
| → | `uart_core` | `data_width_actual` |
| → | `rx_fifo` | `rx_fifo_rd` |

## 宣告

```systemverilog
L164  logic [3:0] data_width_actual;
L187  logic rx_parity_error, rx_parity_error_sticky;
L188  logic rx_frame_error, rx_frame_error_sticky;
L189  logic rx_glitch_error, rx_glitch_error_sticky;
L253  logic       tx_fifo_afull_hw;  // Hardware almost full (from FIFO)
L254  logic       tx_fifo_aempty_hw; // Hardware almost empty (from FIFO)
L303  logic [7:0] rx_fifo_dout;
L304  logic       rx_fifo_rd;
L305  logic       rx_fifo_dval;
L308  logic       rx_fifo_afull_hw;  // Hardware almost full (from FIFO)
L309  logic       rx_fifo_aempty_hw; // Hardware almost empty (from FIFO)
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv)）：

```systemverilog
L167  always_comb begin
L168      case (data_width_sel)
L169          2'b00: data_width_actual = 4'd8; // Default: 8 bits
L170          2'b01: data_width_actual = 4'd7; // 7 bits
L171          2'b10: data_width_actual = 4'd6; // 6 bits
L172          2'b11: data_width_actual = 4'd5; // 5 bits
L173      endcase
L174  end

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

（只列前 120 行，其餘見原始檔。）

行號連結：[L167](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L167-L174)、[L336](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L336-L348)、[L440](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L440-L485)、[L540](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L540-L557)、[L561](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L561-L611)
