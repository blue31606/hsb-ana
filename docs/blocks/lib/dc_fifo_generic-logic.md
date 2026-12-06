# `dc_fifo_generic`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`streaming_cdc`](streaming_cdc.md) › [`dc_fifo_stub`](dc_fifo_stub.md) › [`dc_fifo_generic`](dc_fifo_generic.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`dc_fifo_generic`](dc_fifo_generic.md)。

## 概要

雙時脈 FIFO 的指標與旗標邏輯。寫入端：`wr_en = wr & ~full`（且 init_done）時寫 `lut_mem[wr_ptr]`，二進位指標 `wr_bin` 與 Gray 指標 `wr_gray` 同時前進；讀出端同理，`rd_en` 時讀出 `dout`，下一拍 `dval`。Gray 指標經 `wr_ptr_sync_inst` / `rd_ptr_sync_inst` 同步到對方時脈，再以 XOR 還原成二進位（`rd_bin_wrsync`、`wr_bin_rdsync`）算出各自看到的數量 `wrcount` / `rdcount`。`full` / `afull` / `empty` / `aempty` 都是暫存器輸出，用「下一拍的數量」加上本拍是否還在讀寫提前算好；因為對方指標是同步過來的舊值，旗標偏保守（可能晚幾拍才解除），但不會溢位或讀空。`over` / `under` 標出在滿 / 空時的寫入 / 讀取請求。reset 有同步與非同步兩種寫法。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `din` |
| ← | `rd_ptr_sync_inst` | `rd_gray_wrsync` |
| ← | `rd_ptr_sync_inst` | `rd_gray_wrsync` |
| ← | `u_cdc_reset_handshake` | `rd_init_done`、`wr_init_done` |
| ← | `wr_ptr_sync_inst` | `wr_gray_rdsync` |
| ← | `wr_ptr_sync_inst` | `wr_gray_rdsync` |
| → | `其他（輸出埠）` | `aempty`、`afull`、`dout`、`dval`、`empty`、`full`、`rdcount`、`wrcount` |
| → | `rd_ptr_sync_inst` | `rd_gray` |
| → | `rd_ptr_sync_inst` | `rd_gray` |
| → | `wr_ptr_sync_inst` | `wr_gray` |
| → | `wr_ptr_sync_inst` | `wr_gray` |

### 原始碼

**宣告**

```systemverilog
L57   logic [DATA_WIDTH-1:0] mem     [BUF_DEPTH];
L69   logic wr_init_done;
L70   logic rd_init_done;
L92   logic [ADDR_WIDTH-1:0] wr_bin;
L93   logic [ADDR_WIDTH-1:0] wr_bin_nxt;
L95   logic [ADDR_WIDTH-1:0] wr_gray;
L96   logic [ADDR_WIDTH-1:0] wr_gray_nxt;
L105  logic                wr_en;
L148  logic [ADDR_WIDTH-1:0] rd_bin;
L149  logic [ADDR_WIDTH-1:0] rd_bin_nxt;
L151  logic [ADDR_WIDTH-1:0] rd_gray;
L152  logic [ADDR_WIDTH-1:0] rd_gray_nxt;
L154  logic                rd_en;
L201  logic [ADDR_WIDTH-1:0] rd_gray_wrsync;
L202  logic [ADDR_WIDTH-1:0] rd_bin_wrsync;
L204  logic [ADDR_WIDTH-1:0] wr_gray_rdsync;
L205  logic [ADDR_WIDTH-1:0] wr_bin_rdsync;
L269  logic [ADDR_WIDTH-1:0] rdcount_nxt;
L308  logic [ADDR_WIDTH-1:0] wrcount_nxt;
L347  logic [ADDR_WIDTH-2:0] wr_ptr;
L348  logic [ADDR_WIDTH-2:0] rd_ptr;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv)）

```systemverilog
L84       assign wr_init_done = '1;

L85       assign rd_init_done = '1;

L109    always @ (posedge wrclk) begin
L110      if (wrrst) begin
L111        wr_bin  <= '0;
L112        wr_gray <= '0;
L113      end
L114      else begin
L115        if (wr_en) begin
L116          wr_bin  <= wr_bin_nxt;
L117          wr_gray <= wr_gray_nxt;
L118        end
L119      end
L120    end

L123    always @ (posedge wrclk or posedge rst) begin
L124      if (rst) begin
L125        wr_bin  <= '0;
L126        wr_gray <= '0;
L127      end
L128      else begin
L129        if (wr_en) begin
L130          wr_bin  <= wr_bin_nxt;
L131          wr_gray <= wr_gray_nxt;
L132        end
L133      end
L134    end

L138  assign over        = wr &  full;

L139  assign wr_en       = wr & ~full & wr_init_done;

L141  assign wr_bin_nxt  = wr_bin + 1;

L142  assign wr_gray_nxt = (wr_bin_nxt >> 1) ^ wr_bin_nxt;

L158    always_ff @(posedge rdclk) begin
L159      if (rdrst) begin
L160        rd_bin  <= '0;
L161        rd_gray <= '0;
L162        dval    <= '0;
L163      end
L164      else begin
L165        if (rd_en) begin
L166          rd_bin  <= rd_bin_nxt;
L167          rd_gray <= rd_gray_nxt;
L168        end
L169        dval    <= rd_en;
L170      end
L171    end

L174    always_ff @(posedge rdclk or posedge rst) begin
L175      if (rst) begin
L176        rd_bin  <= '0;
L177        rd_gray <= '0;
L178        dval    <= '0;
L179      end
L180        else begin
L181        if (rd_en) begin
L182          rd_bin  <= rd_bin_nxt;
L183          rd_gray <= rd_gray_nxt;
L184        end
L185        dval    <= rd_en;
L186      end
L187    end

L191  assign rd_en       = rd & ~empty & rd_init_done;

L192  assign under       = rd &  empty;

L194  assign rd_bin_nxt  = rd_bin + 1;

L195  assign rd_gray_nxt = (rd_bin_nxt >> 1) ^ rd_bin_nxt;

L260    assign rd_bin_wrsync[i] = ^(rd_gray_wrsync >> i);

L261    assign wr_bin_rdsync[i] = ^(wr_gray_rdsync >> i);

L273    always_ff @(posedge rdclk) begin
L274      if (rdrst) begin
L275        rdcount  <= '0;
L276        aempty   <= '1;
L277        empty    <= '1;
L278      end
L279      else begin
L280        rdcount  <= !rd_init_done ? '0 : rdcount_nxt;
L281        aempty   <= !rd_init_done ? '1 : (rdcount_nxt == ALMOST_EMPTY+1) ? rd : (rdcount_nxt < ALMOST_EMPTY+1);
L282        empty    <= !rd_init_done ? '1 : ((rdcount_nxt == 1) ? rd : ~|rdcount_nxt);
L283      end
L284    end

L287    always_ff @(posedge rdclk or posedge rst) begin
L288      if (rst) begin
L289        rdcount  <= '0;
L290        aempty   <= '1;
L291        empty    <= '1;
L292      end
L293      else begin
L294        rdcount  <= rdcount_nxt;
L295        aempty   <= (rdcount_nxt == ALMOST_EMPTY+1) ? rd : (rdcount_nxt < ALMOST_EMPTY+1);
L296        empty    <= ((rdcount_nxt == 1) ? rd : ~|rdcount_nxt);
L297      end
L298    end

L302  assign rdcount_nxt = (wr_bin_rdsync - rd_bin);

L312    always_ff @(posedge wrclk) begin
L313      if (wrrst) begin
L314        wrcount  <= '0;
L315        afull    <= '1;
L316        full     <= '1;
L317      end
L318      else begin
L319        wrcount  <= !wr_init_done ? '0 : wrcount_nxt;
L320        afull    <= !wr_init_done ? '1 : (wrcount_nxt == (ALMOST_FULL-1) ? wr : (wrcount_nxt > (ALMOST_FULL-1)));
L321        full     <= !wr_init_done ? '1 : (wrcount_nxt == BUF_DEPTH-1) ? wr : (wrcount_nxt == BUF_DEPTH);
L322      end
L323    end

L326    always_ff @(posedge wrclk or posedge rst) begin
L327      if (rst) begin
L328        wrcount  <= '0;
L329        afull    <= '1;
L330        full     <= '1;
L331      end
L332      else begin
L333        wrcount  <= wrcount_nxt;
L334        afull    <= (wrcount_nxt == (ALMOST_FULL-1) ? wr : (wrcount_nxt > (ALMOST_FULL-1)));
L335        full     <= (wrcount_nxt == BUF_DEPTH-1) ? wr : (wrcount_nxt == BUF_DEPTH);
L336      end
L337    end

L341  assign wrcount_nxt = wr_bin - rd_bin_wrsync;

L350  assign wr_ptr = wr_bin[ADDR_WIDTH-2:0];

L351  assign rd_ptr = rd_bin[ADDR_WIDTH-2:0];

L358      always_ff @(posedge wrclk) begin
L359        if (wr_en) begin
L360          lut_mem[wr_ptr] <= din;
L361        end
L362      end

L363      always_ff @(posedge rdclk) begin
L364        if (rd_en) begin
L365          dout <= lut_mem[rd_ptr];
L366        end
L367      end

L371      always_ff @(posedge wrclk) begin
L372        if (wr_en) begin
L373          blk_mem[wr_ptr] <= din;
L374        end
L375      end

L376      always_ff @(posedge rdclk) begin
L377        if (rd_en) begin
L378          dout <= blk_mem[rd_ptr];
L379        end
L380      end

L384      always_ff @(posedge wrclk) begin
L385        if (wr_en) begin
L386          mem[wr_ptr] <= din;
L387        end
L388      end

L389      always_ff @(posedge rdclk) begin
L390        if (rd_en) begin
L391          dout <= mem[rd_ptr];
L392        end
L393      end
```

行號連結：[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L84-L84)、[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L85-L85)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L109-L120)、[L123](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L123-L134)、[L138](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L138-L138)、[L139](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L139-L139)、[L141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L141-L141)、[L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L142-L142)、[L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L158-L171)、[L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L174-L187)、[L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L191-L191)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L192-L192)、[L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L194-L194)、[L195](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L195-L195)、[L260](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L260-L260)、[L261](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L261-L261)、[L273](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L273-L284)、[L287](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L287-L298)、[L302](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L302-L302)、[L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L312-L323)、[L326](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L326-L337)、[L341](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L341-L341)、[L350](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L350-L350)、[L351](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L351-L351)、[L358](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L358-L362)、[L363](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L363-L367)、[L371](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L371-L375)、[L376](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L376-L380)、[L384](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L384-L388)、[L389](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L389-L393)

</details>
