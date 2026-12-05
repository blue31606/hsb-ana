# `spi_ctrl_fsm`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](spi_ctrl_fsm-logic.svg)](spi_ctrl_fsm-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `spi` | `cmd_ack`、`rd_data`、`rd_data_valid` |
| → | `data_buffer` | `db_addr`、`db_wr_data`、`db_wr_en` |
| → | `其他（輸出埠）` | `o_busy` |
| → | `spi` | `read`、`start`、`stop`、`turnaround`、`write` |

## 宣告

```systemverilog
L134  logic        db_wr_en;
L135  logic [31:0] db_wr_data;
L136  logic [6:0]  db_addr;
L138  logic        rd_data_valid;
L140  logic [7:0]  rd_data;
L150  logic        cmd_ack;
L151  logic        read;
L217  logic        start          ;
L218  logic        write          ;
L219  logic        turnaround     ;
L220  logic        stop           ;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv)）：

```systemverilog
L110  assign stat_reg[0][0]    = o_busy;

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

L206  assign db_apb_s2m.prdata = (!o_busy && (db_apb_m2s.psel && db_apb_m2s.penable)) ? db_rd_data : '0;

L253  assign ack_rise = ({cmd_ack_prev,cmd_ack} == 2'b01);

L256  assign write      = ((state == SPI_CMD) || (state == SPI_WRITE));

L257  assign turnaround = (state == SPI_TURN);

L258  assign read       = ((state == SPI_CMD) || (state == SPI_READ));

L259  assign start      = ((state == SPI_CMD) || (state == SPI_WRITE));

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

L336  assign stop = (state_nxt == SPI_DONE);

L337  assign o_busy = busy;
```

行號連結：[L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L110-L110)、[L154](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L154-L172)、[L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L174-L183)、[L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L206-L206)、[L253](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L253-L253)、[L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L256-L256)、[L257](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L257-L257)、[L258](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L258-L258)、[L259](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L259-L259)、[L311](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L311-L332)、[L336](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L336-L336)、[L337](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L337-L337)
