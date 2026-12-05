# `i2c_ctrl_fsm`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`i2c_ctrl_fsm`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](i2c_ctrl_fsm-logic.svg)](i2c_ctrl_fsm-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i2c_ctrl_byte_inst` | `ack_out`、`i2c_al`、`i2c_busy` |
| ← | `其他（輸入埠）` | `i_start` |
| → | `i2c_ctrl_byte_inst` | `ack_in`、`read`、`stop`、`write` |
| → | `data_buffer` | `db_addr`、`db_wr_data`、`db_wr_en` |
| → | `其他（輸出埠）` | `o_busy` |

## 宣告

```systemverilog
L141  logic        db_wr_en;
L142  logic [31:0] db_wr_data;
L143  logic [6:0]  db_addr;
L153  logic        i2c_busy;
L155  logic        i2c_al;
L157  logic        read;
L224  logic       stop;
L225  logic       write;
L227  logic       ack_in;
L232  logic       ack_out;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv)）：

```systemverilog
L92   assign fsm_start         = ctrl_reg[0][0] && i_start;

L102  assign stat_reg[0][0]    = o_busy;

L161  always_comb begin
L162    db_wr_en = ((db_apb_m2s.psel && db_apb_m2s.penable && db_apb_m2s.pwrite) || (rd_data_valid));
L163    if (o_busy || (fsm_start && (state == I2C_IDLE))) begin
L164      if (cmd_ack && read) begin
L165        db_wr_data = (i2c_db_addr[1:0] == 2'b11) ? {rd_data, db_rd_data[23:0]} :
L166                      (i2c_db_addr[1:0] == 2'b10) ? {db_rd_data[31:24], rd_data, db_rd_data[15:0]} :
L167                      (i2c_db_addr[1:0] == 2'b01) ? {db_rd_data[31:16], rd_data, db_rd_data[7:0]} :
L168                                                    {db_rd_data[31:8],  rd_data} ;
L169      end
L170      else begin
L171        db_wr_data = 8'h0;
L172      end
L173      db_addr = i2c_db_addr[7:2];
L174    end
L175    else begin
L176      db_addr    = (db_apb_m2s.paddr[7:2]);
L177      db_wr_data = db_apb_m2s.pwdata;
L178    end
L179  end

L213  assign rd_data_valid = (ack_rise && read);

L215  assign db_apb_s2m.prdata = (!o_busy && (db_apb_m2s.psel && db_apb_m2s.penable)) ? db_rd_data : '0;

L279  assign write       = ((state == I2C_WRITE)    || (state == I2C_10b_DEV_ADDR) || (state == I2C_RS_10b_DEV_ADDR) ||
L280                        (state == I2C_DEV_ADDR) || (state == I2C_RS_DEV_ADDR));

L282  assign read        = (state == I2C_READ);

L286  always_comb begin
L287    state_nxt = state;
L288    if (ack_out && cmd_ack && (state != I2C_IDLE) && (state != I2C_DONE) && !read) begin
L289      state_nxt = (state == I2C_PERI_NACK) ? I2C_DONE : I2C_PERI_NACK;
L290    end
L291    else begin
L292      case(state)
L293        I2C_IDLE: begin
L294          if (fsm_start && cmd_valid) begin
L295            state_nxt  = (num_wr_bytes == '0) ?
L296                         (is_10b_addr       ) ? I2C_RS_10b_DEV_ADDR : I2C_RS_DEV_ADDR:
L297                         (is_10b_addr       ) ? I2C_10b_DEV_ADDR    : I2C_DEV_ADDR   ;
L298          end
L299        end
L300        I2C_10b_DEV_ADDR: begin
L301          state_nxt = I2C_DEV_ADDR;
L302        end
L303        I2C_DEV_ADDR: begin
L304          state_nxt = I2C_WRITE;
L305        end
L306        I2C_WRITE: begin
L307          if (transaction_cnt == (num_wr_bytes - 1)) begin
L308            state_nxt = (num_rd_bytes != '0) ? (is_10b_addr) ?  I2C_RS_10b_DEV_ADDR : I2C_RS_DEV_ADDR : I2C_DONE;
L309          end
L310        end
L311        I2C_RS_10b_DEV_ADDR: begin
L312          state_nxt = I2C_RS_DEV_ADDR;
L313        end
L314        I2C_RS_DEV_ADDR: begin
L315          state_nxt =  I2C_READ;
L316        end
L317        I2C_READ: begin
L318          state_nxt = (transaction_cnt == (num_rd_bytes-1)) ? I2C_DONE : I2C_READ;
L319        end
L320        I2C_PERI_NACK: begin
L321          state_nxt  =  I2C_DONE;
L322        end
L323        I2C_DONE: begin
L324          if (idle && (trans_cnt < num_trans)) begin
L325            state_nxt = I2C_IDLE;
L326          end
L327          else if (idle && !fsm_start) begin
L328            state_nxt       =  I2C_IDLE;
L329          end
L330          else begin
L331            state_nxt       =  I2C_DONE;
L332          end
L333        end
L334      endcase
L335    end
L336  end

L339  always@(posedge i_aclk) begin
L340    if (i_arst) begin
L341      state           <= I2C_IDLE;
L342      state_prev      <= I2C_IDLE;
L343      transaction_cnt <= '0;
L344      wr_ptr          <= '0;
L345      rd_ptr          <= '0;
L346      i2c_nack        <= '0;
L347      i2c_al_err      <= '0;
L348      cmd_ack_prev    <= '0;
L349      trans_cnt       <= '0;
L350      busy            <= '0;
L351    end
L352    else begin
L353      state           <= (i2c_al) ? I2C_DONE  : ((ack_rise) || ((state == I2C_IDLE) || (state == I2C_DONE) || (state == I2C_PERI_NACK)))
L354                                  ? state_nxt : state;
L355      state_prev      <= state;
L356      transaction_cnt <= ((state != I2C_WRITE) && (state != I2C_READ)) ? '0 : transaction_cnt + ack_rise;
L357      wr_ptr          <= (state == I2C_WRITE) ? wr_ptr + ack_rise : (!fsm_start && !busy) ? '0 : wr_ptr;
L358      rd_ptr          <= (state == I2C_READ)  ? rd_ptr + ack_rise : (!fsm_start && !busy) ? '0 : rd_ptr;
L359      i2c_nack        <= (state == I2C_PERI_NACK) ? 1'b1 : (state == I2C_IDLE) ? 1'b0 : i2c_nack;
L360      i2c_al_err      <= (i2c_al) ? 1'b1 : (state == I2C_IDLE) ? 1'b0 : i2c_al_err;
L361      cmd_ack_prev    <= cmd_ack;
L362      trans_cnt       <=  ((state == I2C_IDLE) && !fsm_start            ) ? 'd1            :
L363                          ((state == I2C_IDLE && state_prev == I2C_DONE)) ? trans_cnt + 1  : trans_cnt;
L364      busy            <= (!busy && (state == I2C_IDLE) && fsm_start && cmd_valid)           ? '1 :
L365                          (busy && (state == I2C_DONE) && idle && (trans_cnt >= num_trans)) ? '0 : busy;
L366    end
L367  end

L369  assign stop = ((state_nxt == I2C_DONE) || (state_nxt == I2C_PERI_NACK)) && (state_nxt != state);

L370  assign ack_in = ((state_nxt == I2C_DONE) && (state == I2C_READ));

L371  assign o_busy = busy;
```

行號連結：[L92](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L92-L92)、[L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L102-L102)、[L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L161-L179)、[L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L213-L213)、[L215](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L215-L215)、[L279](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L279-L280)、[L282](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L282-L282)、[L286](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L286-L336)、[L339](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L339-L367)、[L369](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L369-L369)、[L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L370-L370)、[L371](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L371-L371)
