# `ctrl_bus_evt_fsm`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › [`ctrl_bus_evt_fsm`](ctrl_bus_evt_fsm.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](ctrl_bus_evt_fsm-logic.svg)](ctrl_bus_evt_fsm-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_priority_arb` | `evt_arb_gnt` |
| ← | `u_reg_fifo` | `fifo_dval`、`fifo_empty` |
| ← | `其他（輸入埠）` | `i_timeout` |
| ← | `u_config_ram` | `ram_data`、`ram_data_valid` |
| → | `u_priority_arb` | `IDLE`、`evt_state`、`fifo_active`、`mask` |
| → | `u_reg_fifo` | `fifo_rd` |
| → | `APB（輸出埠）` | `o_apb_m2s` |
| → | `其他（輸出埠）` | `o_error`、`o_evt_vec`、`o_timeout` |
| → | `u_config_ram` | `ram_addr`、`ram_rd_en`、`ram_wr_data`、`ram_wr_en` |

## 宣告

```systemverilog
L68   logic [31:0] ram_addr;
L69   logic [31:0] ram_data;
L70   logic        ram_data_valid;
L71   logic        ram_wr_en;
L72   logic [31:0] ram_wr_data;
L73   logic        ram_rd_en;
L100  logic        fifo_rd;
L101  logic        fifo_dval;
L103  logic        fifo_empty;
L123  logic [W_EVENT-1:0]     mask;
L125  logic                   fifo_active;
L127  logic [W_EVENT-1:0]     evt_arb_gnt;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv)）：

```systemverilog
L132  always_ff @(posedge i_aclk) begin
L133    if (i_arst) begin
L134      mask         <= '0;
L135      fifo_rd      <= '0;
L136      fifo_active  <= '0;
L137      fifo_empty_r <= '1;
L138    end
L139    else begin
L140      if (!fifo_empty && !fifo_rd) begin
L141        if (!fifo_active) begin
L142          mask        <= '0;
L143          fifo_rd     <= '0;
L144          fifo_active <= '1;
L145        end
L146        else if (((req&evt_arb_gnt) == '0) && (evt_state == IDLE)) begin
L147          mask        <= '0;
L148          fifo_rd     <= '1; // Pop fifo if all requests are served
L149          fifo_active <= '0;
L150        end
L151        else begin
L152          mask        <= (mask|evt_arb_gnt); // Mask out all served requests
L153          fifo_rd     <= '0;
L154          fifo_active <= '1;
L155        end
L156      end
L157      else begin
L158        mask        <= '0;
L159        fifo_rd     <= '0;
L160        fifo_active <= '0;
L161      end
L162    end
L163  end

L175  always_comb begin
L176    evt_arb_gnt_idx = '0;
L177    for (int j=0;j<W_EVENT;j=j+1) begin
L178      if (evt_arb_gnt[j]) begin
L179        evt_arb_gnt_idx = j;
L180      end
L181    end
L182  end

L197  always_ff @(posedge i_aclk) begin
L198    if (i_arst) begin
L199      timer_cnt       <= '0;
L200      fsm_timeout     <= 1'b0;
L201      evt_vec_timeout <= '0;
L202    end
L203    else begin
L204      if (timer_cnt == i_timeout) begin
L205        timer_cnt   <= '0;
L206        fsm_timeout <= (i_timeout != '0);
L207      end
L208      else if (evt_state == IDLE) begin
L209        timer_cnt   <= '0;
L210        fsm_timeout <= 1'b0;
L211      end
L212      else begin
L213        timer_cnt   <= timer_cnt + 1;
L214        fsm_timeout <= 1'b0;
L215      end
L216      if (fsm_timeout) begin
L217        evt_vec_timeout <= evt_arb_gnt_idx;
L218      end
L219    end
L220  end

L241  always_ff @(posedge i_aclk) begin
L242    if (i_arst) begin
L243      evt_state <= IDLE;
L244      psel      <= 1'b0;
L245      penable   <= 1'b0;
L246      pwrite    <= 1'b0;
L247      paddr     <= '0;
L248      pwdata    <= '0;
L249      cnt       <= '1;
L250      val_mask  <= '0;
L251      ram_addr  <= '0;
L252      r_evt_idx <= '0;
L253      opcode    <= OPCODE_NOP;
L254      fsm_error <= 1'b0;
L255      cmd       <= '0;
L256      seq       <= '0;
L257      rd_data   <= '0;
L258    end
L259    else begin
L260      if (fsm_timeout || fsm_error) begin
L261        evt_state <= IDLE;
L262        fsm_error <= 1'b0;
L263        psel      <= 1'b0;
L264        penable   <= 1'b0;
L265        pwrite    <= 1'b0;
L266        paddr     <= '0;
L267      end
L268      else begin
L269        if (ram_data_valid || (evt_state == IDLE)) begin
L270          case(evt_state)
L271            IDLE: begin
L272              psel      <= 1'b0;
L273              penable   <= 1'b0;
L274              pwrite    <= 1'b0;
L275              paddr     <= '0;
L276              if (|evt_arb_gnt) begin
L277                evt_state <= SET_ADDR;
L278                r_evt_idx <= evt_arb_gnt_idx;
L279                ram_addr  <= evt_arb_gnt_idx;
L280              end
L281            end
L282            SET_ADDR: begin
L283              psel      <= 1'b0;
L284              penable   <= 1'b0;
L285              pwrite    <= 1'b0;
L286              seq       <= '0;
L287              cnt       <= '1;
L288              evt_state <= LD_PTR;
L289            end
L290            LD_PTR: begin
L291              ram_addr  <= {2'h0,ram_data[31:2]};
L292              evt_state <= JUMP;
L293            end
L294            JUMP: begin
L295              evt_state <= LD_CMD;
L296              ram_addr  <= ram_addr + 1;
L297            end
L298            LD_CMD: begin
L299              cmd       <= ram_data[31:0];
L300              evt_state <= LD_ADDR;
L301              ram_addr  <= ram_addr + 1;
L302              seq       <= '0;
L303            end
L304            LD_ADDR: begin
L305              paddr     <= ram_data[31:0];
L306              evt_state <= (ram_data[31:0] == '1) ? APB_DONE : LD_DATA;
L307              ram_addr  <= (cmd[seq_addr+1]) ? ram_addr : ram_addr + 1;
L308              opcode    <= opcode_t'({cmd[seq_addr+1],cmd[seq_addr]});
L309            end
L310            LD_DATA: begin
L311              pwdata    <= ram_data[31:0];
L312              evt_state <= LD_MASK;
L313              pwrite    <= (opcode == OPCODE_WRITE);
L314              ram_addr  <= (opcode == OPCODE_POLL) ? ram_addr + 1 : ram_addr;
L315              psel      <= 1'b1;
L316            end
L317            LD_MASK: begin
L318              val_mask  <= ram_data[31:0];
L319              evt_state <= APB_WAIT;
L320              penable   <= 1'b1;
L321            end
L322            APB_WAIT: begin
L323              if (i_apb_s2m.pready) begin
L324                rd_data   <= i_apb_s2m.prdata;
L325                fsm_error <= i_apb_s2m.pserr;
L326                psel      <= 1'b0;
L327                penable   <= 1'b0;
L328                pwrite    <= 1'b0;
L329                evt_state <= (opcode == OPCODE_READ) ? LATCH_DATA : APB_COMPARE;
L330              end
L331              else begin
L332                penable <= 1'b1;
L333              end
L334            end
L335            LATCH_DATA: begin
L336              evt_state <= ADV_DATA;
L337              ram_addr  <= ram_addr + 1;
L338            end
L339            ADV_DATA: begin
L340              evt_state <= (seq == '1) ? LD_CMD : LD_ADDR;
L341              ram_addr  <= ram_addr + 1;
L342              seq       <= seq + 1;
L343            end
L344            APB_COMPARE: begin
L345              if ((opcode == OPCODE_WRITE)) begin
L346                evt_state <= (seq == '1) ? LD_CMD : LD_ADDR;
L347                ram_addr  <= ram_addr + 1;
L348                seq       <= seq + 1;
L349              end
L350              else begin
L351                if (cnt == '1) begin
L352                  if ((rd_data&val_mask) == pwdata) begin
L353                    evt_state <= (seq == '1) ? LD_CMD : LD_ADDR;
L354                    ram_addr  <= ram_addr + 1;
L355                    seq       <= seq + 1;
L356                  end
L357                  else begin
L358                    evt_state <= APB_WAIT;   // Repeat Instruction
L359                    psel      <= 1'b1;
L360                  end
L361                  cnt       <= '0;
L362                end
L363                else begin
L364                  cnt       <= cnt + 1;
L365                end
L366              end
L367            end
L368            APB_DONE: begin
L369              evt_state <= IDLE;
L370            end
L371          endcase
L372        end
L373      end
L374    end
L375  end
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L132](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L132-L163)、[L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L175-L182)、[L197](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L197-L220)、[L241](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L241-L375)
