# `spi_ctrl_fsm`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`spi_ctrl_fsm`](README.md)。

## 概要

SPI 交易層：把軟體寫在 data buffer 裡的一筆交易（命令長度、寫入長度、讀取長度、turnaround 長度）拆成一連串 byte 命令交給 `spi`。`fsm_start` 時若設定合法就開始（`busy`，同時放在狀態暫存器 bit 0），否則設 `cmd_err`。狀態依序 SPI_CMD（送命令 / 位址 byte）→ SPI_WRITE（寫入資料 byte）→ SPI_TURN（需要時插入 turnaround）→ SPI_READ（讀取 byte）→ SPI_DONE，每個 byte 完成（`cmd_ack` 上升）才前進，`transaction_cnt` 計數已送的 byte，最後一個 byte 拉 `stop` 讓 CS 拉高。讀到的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`），交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 存取。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `spi` | `cmd_ack`、`rd_data`、`rd_data_valid` |
| → | `data_buffer` | `db_addr`、`db_wr_data`、`db_wr_en` |
| → | `其他（輸出埠）` | `o_busy` |
| → | `spi` | `read`、`start`、`stop`、`turnaround`、`write` |

### 原始碼

**宣告**

```systemverilog
L39   logic [31:0] ctrl_reg [5];
L40   logic [31:0] stat_reg [1];
L42   logic     isCtrlAddr;
L81   logic [15:0]   num_wr_bytes   ;
L82   logic [15:0]   num_rd_bytes   ;
L83   logic          fsm_start      ;
L84   logic          cmd_valid      ;
L85   logic          spi_done       ;
L86   logic          cmd_err        ;
L90   logic [7:0] num_cmd_bytes;
L91   logic [7:0] turnaround_len ;
L93   logic [3:0]   prescaler      ;
L94   logic [1:0]   spi_mode       ;
L95   logic [2:0]   targ_sel       ;
L96   logic [1:0]   spi_width      ;
L98   logic  [$clog2(NUM_INST)-1:0] reg_bus_en;
L134  logic        db_wr_en;
L135  logic [31:0] db_wr_data;
L136  logic [6:0]  db_addr;
L137  logic [31:0] db_rd_data;
L138  logic        rd_data_valid;
L139  logic        rd_data_valid_q;
L140  logic [7:0]  rd_data;
L141  logic [8:0]  spi_db_addr        ;
L142  logic [8:0]  spi_db_rd_addr     ;
L143  logic [8:0]  transaction_cnt    ;
L144  logic [8:0]  rd_transaction_cnt ;
L145  logic [7:0]  spi_db_data        ;
L146  logic        ack_rise ;
L147  logic        cmd_ack_prev;
L148  logic        busy;
L149  logic        spi_busy;
L150  logic        cmd_ack;
L151  logic        read;
L152  logic        db_pready;
L217  logic        start          ;
L218  logic        write          ;
L219  logic        turnaround     ;
L220  logic        stop           ;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv)）

```systemverilog
L100  assign fsm_start         = ctrl_reg[0][0];

L101  assign reg_bus_en        = ctrl_reg[1][$clog2(NUM_INST):0];

L102  assign num_wr_bytes      = ctrl_reg[2][15:0];

L103  assign num_rd_bytes      = ctrl_reg[2][31:16];

L104  assign prescaler         = ctrl_reg[3][3:0];

L105  assign spi_mode          = ctrl_reg[3][5:4];

L106  assign spi_width         = ((state == SPI_WRITE) || (state == SPI_READ)) ? ctrl_reg[3][9:8] : 2'b0;

L107  assign turnaround_len    = ctrl_reg[4][7:0];

L108  assign num_cmd_bytes     = ctrl_reg[4][15:8];

L110  assign stat_reg[0][0]    = o_busy;

L111  assign stat_reg[0][1]    = cmd_err;

L112  assign stat_reg[0][4]    = spi_done;

L113  assign stat_reg[0][31:5] = '0;

L114  assign stat_reg[0][3:2]  = '0;

L116  assign ctrl_apb_m2s.psel    = (isCtrlAddr && i_apb_m2s.psel);

L117  assign ctrl_apb_m2s.penable = i_apb_m2s.penable;

L118  assign ctrl_apb_m2s.paddr   = i_apb_m2s.paddr  ;

L119  assign ctrl_apb_m2s.pwdata  = i_apb_m2s.pwdata ;

L120  assign ctrl_apb_m2s.pwrite  = i_apb_m2s.pwrite ;

L122  assign db_apb_m2s.psel      = (!isCtrlAddr && i_apb_m2s.psel);

L123  assign db_apb_m2s.penable   = i_apb_m2s.penable;

L124  assign db_apb_m2s.paddr     = {24'h0,i_apb_m2s.paddr[7:0]};

L125  assign db_apb_m2s.pwdata    = i_apb_m2s.pwdata ;

L126  assign db_apb_m2s.pwrite    = i_apb_m2s.pwrite ;

L127  assign o_apb_s2m            = (isCtrlAddr) ? ctrl_apb_s2m : db_apb_s2m;

L128  assign o_bus_en = reg_bus_en;

L154  always_comb begin
L155    db_wr_en = ((db_apb_m2s.psel && db_apb_m2s.penable && db_apb_m2s.pwrite) || (rd_data_valid_q));
L156    if (o_busy || fsm_start) begin
L157      if (rd_data_valid_q) begin
L158        db_wr_data = (spi_db_rd_addr[1:0] == 2'b11) ? {rd_data, db_rd_data[23:0]} :
L159                      (spi_db_rd_addr[1:0] == 2'b10) ? {db_rd_data[31:24], rd_data, db_rd_data[15:0]} :
L160                      (spi_db_rd_addr[1:0] == 2'b01) ? {db_rd_data[31:16], rd_data, db_rd_data[7:0]} :
L161                                                      {db_rd_data[31:8],  rd_data} ;
L162      end
L163      else begin
L164        db_wr_data = 8'h0;
L165      end
L166      db_addr = (rd_data_valid || rd_data_valid_q) ? spi_db_rd_addr[7:2] : spi_db_addr[7:2];
L167    end
L168    else begin
L169      db_addr    = db_apb_m2s.paddr[7:2];
L170      db_wr_data = db_apb_m2s.pwdata;
L171    end
L172  end

L174  always@(posedge i_aclk) begin
L175    if (i_arst) begin
L176      db_pready       <= 1'b0;
L177      rd_data_valid_q <= '0;
L178    end
L179    else begin
L180      db_pready       <= (db_apb_m2s.psel && db_apb_m2s.penable);
L181      rd_data_valid_q <= rd_data_valid;
L182    end
L183  end

L204  assign isCtrlAddr    = !i_apb_m2s.paddr[8];

L205  assign db_apb_s2m.pready = db_pready && (db_apb_m2s.psel && db_apb_m2s.penable); // Delay 1 clock cycle

L206  assign db_apb_s2m.prdata = (!o_busy && (db_apb_m2s.psel && db_apb_m2s.penable)) ? db_rd_data : '0;

L207  assign db_apb_s2m.pserr  = '0;

L213  assign spi_db_data = db_rd_data[spi_db_addr[1:0]*8+:8];  //spi_db_data[7:2] selects the dword, spi_db_data[1:0] selects the byte

L214  assign spi_db_rd_addr = spi_db_addr - 1'b1;

L253  assign ack_rise = ({cmd_ack_prev,cmd_ack} == 2'b01);

L254  assign cmd_valid  = (num_wr_bytes >= num_cmd_bytes);

L256  assign write      = ((state == SPI_CMD) || (state == SPI_WRITE));

L257  assign turnaround = (state == SPI_TURN);

L258  assign read       = ((state == SPI_CMD) || (state == SPI_READ));

L259  assign start      = ((state == SPI_CMD) || (state == SPI_WRITE));

L261  always_comb begin
L262    state_nxt = state;
L263    case(state)
L264      SPI_IDLE: begin
L265        if (fsm_start) begin
L266          if (cmd_valid) begin
L267            state_nxt = (num_cmd_bytes == 3'h0) ?
L268                        (num_wr_bytes == '0)    ? SPI_READ  :
L269                                                  SPI_WRITE :
L270                                                   SPI_CMD  ;
L271          end
L272          else begin
L273            state_nxt = SPI_DONE;
L274          end
L275        end
L276      end
L277      SPI_CMD: begin
L278        if ((1+transaction_cnt) == num_cmd_bytes) begin
L279          state_nxt = (num_cmd_bytes != num_wr_bytes) ? SPI_WRITE :
L280                      (turnaround_len != '0 )         ? SPI_TURN  :
L281                      (num_rd_bytes != '0)            ? SPI_READ  :
L282                                                        SPI_DONE  ;
L283        end
L284      end
L285      SPI_WRITE: begin
L286        if ((1+transaction_cnt) == num_wr_bytes) begin
L287          state_nxt = (turnaround_len != 4'h0)        ? SPI_TURN  :
L288                      (num_rd_bytes != 8'h0)          ? SPI_READ  :
L289                                                        SPI_DONE  ;
L290        end
L291      end
L292      SPI_TURN: begin
L293        state_nxt =  (num_rd_bytes != 8'h0)          ? SPI_READ  :
L294                                                        SPI_DONE  ;
L295      end
L296      SPI_READ: begin
L297        if ((rd_transaction_cnt+1) == (num_rd_bytes+num_cmd_bytes)) begin
L298          state_nxt = SPI_DONE;
L299        end
L300      end
L301      SPI_DONE: begin
L302        if (!spi_busy && !fsm_start) begin
L303          state_nxt = SPI_IDLE;
L304        end
L305      end
L306    endcase
L307  end

L311  always @(posedge i_aclk) begin
L312    if (i_arst) begin
L313      state              <=  SPI_IDLE ;
L314      transaction_cnt    <= '0;
L315      cmd_ack_prev       <= '0;
L316      cmd_err            <= '0;
L317      busy               <= '0;
L318      rd_transaction_cnt <= '0;
L319    end
L320    else begin
L321      state              <= ((ack_rise) || ((state == SPI_IDLE) || (state == SPI_DONE))) ? state_nxt : state;
L322      transaction_cnt    <= ((state != SPI_WRITE) && (state!=SPI_CMD) && (state != SPI_READ)) ? '0 : transaction_cnt + ack_rise;
L323      rd_transaction_cnt <= (state == SPI_IDLE)                       ? '0:
L324                            (state == SPI_CMD) || (state == SPI_READ) ? rd_transaction_cnt + ack_rise:
L325                                                                        rd_transaction_cnt;
L326      cmd_ack_prev       <= cmd_ack;
L327      cmd_err            <= (!cmd_valid && fsm_start) ? '1 :
L328                              (state == SPI_IDLE)      ? '0 : cmd_err;
L329      busy               <= (!busy && (state == SPI_IDLE) && fsm_start && cmd_valid)          ? '1 :
L330                              (busy && (state == SPI_DONE) && !spi_busy) ? '0 : busy;
L331    end
L332  end

L335  assign spi_db_addr = ((state == SPI_READ) || (state == SPI_DONE)) ? rd_transaction_cnt : transaction_cnt;

L336  assign stop = (state_nxt == SPI_DONE);

L337  assign o_busy = busy;

L338  assign spi_done = (state == SPI_DONE) && (!spi_busy);
```

行號連結：[L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L100-L100)、[L101](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L101-L101)、[L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L102-L102)、[L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L103-L103)、[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L104-L104)、[L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L105-L105)、[L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L106-L106)、[L107](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L107-L107)、[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L108-L108)、[L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L110-L110)、[L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L111-L111)、[L112](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L112-L112)、[L113](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L113-L113)、[L114](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L114-L114)、[L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L116-L116)、[L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L117-L117)、[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L118-L118)、[L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L119-L119)、[L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L120-L120)、[L122](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L122-L122)、[L123](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L123-L123)、[L124](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L124-L124)、[L125](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L125-L125)、[L126](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L126-L126)、[L127](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L127-L127)、[L128](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L128-L128)、[L154](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L154-L172)、[L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L174-L183)、[L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L204-L204)、[L205](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L205-L205)、[L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L206-L206)、[L207](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L207-L207)、[L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L213-L213)、[L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L214-L214)、[L253](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L253-L253)、[L254](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L254-L254)、[L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L256-L256)、[L257](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L257-L257)、[L258](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L258-L258)、[L259](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L259-L259)

</details>
