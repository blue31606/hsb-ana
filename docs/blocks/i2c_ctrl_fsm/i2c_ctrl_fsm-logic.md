# `i2c_ctrl_fsm`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`i2c_ctrl_fsm`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`i2c_ctrl_fsm`](README.md)。

## 概要

I2C 交易層：把軟體寫在 data buffer 裡的一筆交易（裝置位址、要寫的 byte 數、要讀的 byte 數）拆成一連串 byte 命令交給 `i2c_ctrl_byte_inst`。`ctrl_reg[0][0]` 且 `i_start` 時開始：先送裝置位址（10 bit 位址多一個 `I2C_10b_DEV_ADDR`），寫 `num_wr_bytes` 個 byte；若還要讀，送 repeated start + 位址（`I2C_RS_DEV_ADDR`），再讀 `num_rd_bytes` 個 byte，最後一個讀取 byte 回 NACK（`ack_in`）並送 STOP。狀態只在 byte 層回報完成（`ack_rise`）時前進；寫入時從端 NACK 進 `I2C_PERI_NACK` 記錄錯誤並結束，arbitration lost 直接到 DONE。可連續做 `num_trans` 筆交易。讀回的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`）；交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 讀寫。`o_busy` 同時放在狀態暫存器 bit 0。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i2c_ctrl_byte_inst` | `ack_out`、`i2c_al`、`i2c_busy` |
| ← | `其他（輸入埠）` | `i_start` |
| → | `i2c_ctrl_byte_inst` | `ack_in`、`read`、`stop`、`write` |
| → | `data_buffer` | `db_addr`、`db_wr_data`、`db_wr_en` |
| → | `其他（輸出埠）` | `o_busy` |

### 原始碼

**宣告**

```systemverilog
L48   logic [31:0] ctrl_reg [6];
L49   logic [31:0] stat_reg [1];
L51   logic     isCtrlAddr;
L76   logic [15:0]   num_wr_bytes   ;
L77   logic [15:0]   num_rd_bytes   ;
L78   logic [9:0]    device_address ;
L79   logic [15:0]   clk_cnt        ;
L80   logic [31:0]   i2c_scl_timeout;
L81   logic          is_10b_addr    ;
L82   logic          fsm_start      ;
L83   logic          i2c_nack       ;
L84   logic          i2c_al_err     ;
L85   logic          cmd_valid      ;
L86   logic          i2c_done       ;
L87   logic [7:0]    num_trans      ;
L90   logic  [$clog2(NUM_INST)-1:0] reg_bus_en;
L141  logic        db_wr_en;
L142  logic [31:0] db_wr_data;
L143  logic [6:0]  db_addr;
L144  logic [31:0] db_rd_data;
L145  logic        rd_data_valid;
L146  logic [7:0]  i2c_db_addr        ;
L147  logic [8:0]  transaction_cnt    ;
L148  logic [8:0]  wr_ptr             ;
L149  logic [8:0]  rd_ptr             ;
L150  logic [7:0]  rd_data            ;
L151  logic        ack_rise ;
L152  logic        cmd_ack_prev;
L153  logic        i2c_busy;
L154  logic        idle;
L155  logic        i2c_al;
L156  logic        cmd_ack;
L157  logic        read;
L158  logic        db_pready;
L159  logic [7:0]  trans_cnt;
L223  logic       start;
L224  logic       stop;
L225  logic       write;
L226  logic       ack_stretch;
L227  logic       ack_in;
L228  logic [7:0] din;
L229  logic       busy;
L232  logic       ack_out;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv)）

```systemverilog
L92   assign fsm_start         = ctrl_reg[0][0] && i_start;

L93   assign is_10b_addr       = ctrl_reg[0][1];

L94   assign device_address    = ctrl_reg[0][25:16];

L95   assign reg_bus_en        = ctrl_reg[1][$clog2(NUM_INST):0];

L96   assign num_wr_bytes      = ctrl_reg[2][15:0];

L97   assign num_rd_bytes      = ctrl_reg[2][31:16];

L98   assign clk_cnt           = ctrl_reg[3][15:0];

L99   assign i2c_scl_timeout   = ctrl_reg[4];

L100  assign num_trans         = ctrl_reg[5][7:0];

L102  assign stat_reg[0][0]    = o_busy;

L103  assign stat_reg[0][1]    = '0;

L104  assign stat_reg[0][2]    = i2c_al_err;

L105  assign stat_reg[0][3]    = i2c_nack;

L106  assign stat_reg[0][4]    = i2c_done;

L107  assign stat_reg[0][31:5] = '0;

L110  assign ctrl_apb_m2s.psel    = (isCtrlAddr && i_apb_m2s.psel);

L111  assign ctrl_apb_m2s.penable = i_apb_m2s.penable;

L112  assign ctrl_apb_m2s.paddr   = i_apb_m2s.paddr  ;

L113  assign ctrl_apb_m2s.pwdata  = i_apb_m2s.pwdata ;

L114  assign ctrl_apb_m2s.pwrite  = i_apb_m2s.pwrite ;

L116  assign db_apb_m2s.psel      = (!isCtrlAddr && i_apb_m2s.psel);

L117  assign db_apb_m2s.penable   = i_apb_m2s.penable;

L118  assign db_apb_m2s.paddr     = {24'h0,i_apb_m2s.paddr[7:0]};

L119  assign db_apb_m2s.pwdata    = i_apb_m2s.pwdata ;

L120  assign db_apb_m2s.pwrite    = i_apb_m2s.pwrite ;

L121  assign o_apb_s2m            = (isCtrlAddr) ? ctrl_apb_s2m : db_apb_s2m;

L123  assign o_bus_en = reg_bus_en;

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

L181  assign i2c_db_addr = (state == I2C_WRITE) ? wr_ptr : rd_ptr;

L183  always @(posedge i_aclk) begin
L184    if (i_arst) begin
L185      db_pready <= 1'b0;
L186    end
L187    else begin
L188      db_pready <= (db_apb_m2s.psel && db_apb_m2s.penable);
L189    end
L190  end

L212  assign isCtrlAddr    = (!i_apb_m2s.paddr[8]);

L213  assign rd_data_valid = (ack_rise && read);

L214  assign db_apb_s2m.pready = (db_apb_m2s.psel && db_apb_m2s.penable) && db_pready;  // Delay 1 clock cycle

L215  assign db_apb_s2m.prdata = (!o_busy && (db_apb_m2s.psel && db_apb_m2s.penable)) ? db_rd_data : '0;

L216  assign db_apb_s2m.pserr  = '0;

L235  assign din = (state == I2C_10b_DEV_ADDR)    ? {5'b11110, device_address[9:8],1'b0}   : // CMD code + Addr + Write
L236               (state == I2C_DEV_ADDR)        ? ((is_10b_addr) ? {device_address[7:0]} : {device_address[6:0],1'b0}): // Addr + Write
L237               (state == I2C_RS_10b_DEV_ADDR) ? {5'b11110, device_address[9:8],1'b1}   :  // Addr + Read
L238               (state == I2C_RS_DEV_ADDR)     ? ((is_10b_addr) ? {device_address[7:0]} : {device_address[6:0],1'b1}): // Addr + Read
L239                                                           db_rd_data[i2c_db_addr[1:0]*8+:8];

L276  assign ack_rise = ({cmd_ack_prev,cmd_ack} == 2'b01);

L278  assign cmd_valid   = (num_trans != '0) ? (num_wr_bytes >= num_rd_bytes) : '1;

L279  assign write       = ((state == I2C_WRITE)    || (state == I2C_10b_DEV_ADDR) || (state == I2C_RS_10b_DEV_ADDR) ||
L280                        (state == I2C_DEV_ADDR) || (state == I2C_RS_DEV_ADDR));

L282  assign read        = (state == I2C_READ);

L283  assign start       = (is_10b_addr) ? ((state == I2C_10b_DEV_ADDR) || (state == I2C_RS_10b_DEV_ADDR)):
L284                                       ((state == I2C_DEV_ADDR    ) || (state == I2C_RS_DEV_ADDR));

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

L372  assign i2c_done = (state == I2C_DONE) && idle;

L374  assign o_data = rd_data;

L375  assign o_data_valid = rd_data_valid;
```

行號連結：[L92](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L92-L92)、[L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L93-L93)、[L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L94-L94)、[L95](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L95-L95)、[L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L96-L96)、[L97](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L97-L97)、[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L98-L98)、[L99](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L99-L99)、[L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L100-L100)、[L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L102-L102)、[L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L103-L103)、[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L104-L104)、[L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L105-L105)、[L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L106-L106)、[L107](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L107-L107)、[L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L110-L110)、[L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L111-L111)、[L112](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L112-L112)、[L113](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L113-L113)、[L114](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L114-L114)、[L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L116-L116)、[L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L117-L117)、[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L118-L118)、[L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L119-L119)、[L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L120-L120)、[L121](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L121-L121)、[L123](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L123-L123)、[L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L161-L179)、[L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L181-L181)、[L183](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L183-L190)、[L212](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L212-L212)、[L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L213-L213)、[L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L214-L214)、[L215](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L215-L215)、[L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L216-L216)、[L235](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L235-L239)、[L276](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L276-L276)、[L278](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L278-L278)、[L279](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L279-L280)、[L282](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L282-L282)

</details>
