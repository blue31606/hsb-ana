# `dc_fifo_generic`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`streaming_cdc`](streaming_cdc.md) › [`dc_fifo_stub`](dc_fifo_stub.md) › [`dc_fifo_generic`](dc_fifo_generic.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](dc_fifo_generic-logic.svg)](dc_fifo_generic-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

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

## 宣告

```systemverilog
L69   logic wr_init_done;
L70   logic rd_init_done;
L95   logic [ADDR_WIDTH-1:0] wr_gray;
L151  logic [ADDR_WIDTH-1:0] rd_gray;
L201  logic [ADDR_WIDTH-1:0] rd_gray_wrsync;
L204  logic [ADDR_WIDTH-1:0] wr_gray_rdsync;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv)）：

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
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L84-L84)、[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L85-L85)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L109-L120)、[L123](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L123-L134)、[L138](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L138-L138)、[L139](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L139-L139)、[L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L158-L171)、[L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L174-L187)、[L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L191-L191)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L192-L192)、[L260](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L260-L260)、[L261](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L261-L261)、[L273](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L273-L284)、[L287](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L287-L298)、[L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L312-L323)、[L326](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L326-L337)、[L358](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L358-L362)、[L363](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L363-L367)
