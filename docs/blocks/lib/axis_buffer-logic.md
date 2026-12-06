# `axis_buffer`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_buffer`](axis_buffer.md)。

## 概要

這段是 axis_buffer 的封包計數與延遲控制。(1) `gbx_axis_tkcnt` 把 gearbox 輸出的 `tkeep` 轉成「最後一個有效 byte 的索引」，跟資料一起存進 FIFO；讀出端再把 `reg_axis_tkcnt` 還原成連續的 `reg_axis_tkeep`（索引以下全 1）——FIFO 裡只存索引，省寬度。(2) 寫入端每寫完一個封包，封包計數（Gray code）`in_pkt_cnt_gray` 打一拍成 `in_pkt_cnt_gray_r` 送到 `u_pkt_cnt_sync` 跨到讀出端；讀出端比較同步後的計數與自己的 `out_pkt_cnt_gray_nxt`，不同就表示有完整封包可讀（`packet_available`），所以輸出一律是整包。(3) `wait_latency` / `latency_cnt`：FIFO 空或剛送完一包時進入等待，計數到 `LATENCY_CNT` 才再開始讀；之後的封包用 `latency_buffer` 存下的偏移（`latency_offset_out`）接續，讓封包之間保持固定延遲。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_axis_in_gearbox` | `gbx_axis_tkeep` |
| ← | `u_pkt_cnt_sync` | `in_pkt_cnt_gray_sync` |
| ← | `latency_buffer` | `latency_offset_out`、`rdval_latency` |
| ← | `latency_buffer` | `latency_offset_out`、`rdval_latency` |
| ← | `u_axis_reg` | `reg_axis_tkcnt` |
| → | `u_pkt_cnt_sync` | `in_pkt_cnt_gray_r` |
| → | `u_latency_cdc` | `latency_cnt` |
| → | `u_axis_out_gearbox` | `reg_axis_tkeep` |

### 原始碼

**宣告**

```systemverilog
L82   logic                                 gbx_axis_tlast;
L83   logic   [CENTER_WIDTH-1:0]            gbx_axis_tdata;
L84   logic   [(CENTER_WIDTH/8)-1:0]        gbx_axis_tkeep;
L85   logic                                 gbx_axis_tvalid;
L86   logic   [CENTER_WUSER-1:0]            gbx_axis_tuser;
L87   logic                                 gbx_axis_tready;
L88   logic   [CENTER_KEEP_CNT_WIDTH-1:0]   gbx_axis_tkcnt;
L115  logic   [FIFO_DWIDTH-1:0]             fifo_din;
L116  logic   [FIFO_DWIDTH-1:0]             fifo_dout;
L117  logic                                 fifo_empty;
L118  logic                                 fifo_rden;
L119  logic                                 fifo_afull;
L120  logic                                 fifo_full;
L122  logic                                 fifo_rdval;
L123  logic                                 fifo_wren;
L124  logic   [FIFO_ADDR_W-1:0]             fifo_count;
L125  logic                                 fifo_aempty;
L126  logic                                 cdc_axis_tlast;
L127  logic                                 w_cdc_axis_tlast;
L128  logic   [CENTER_WIDTH-1:0]            cdc_axis_tdata;
L129  logic                                 cdc_axis_tvalid;
L130  logic   [CENTER_WUSER-1:0]            cdc_axis_tuser;
L131  logic                                 cdc_axis_tready;
L132  logic   [CENTER_KEEP_CNT_WIDTH-1:0]   cdc_axis_tkcnt;
L133  logic                                 cdc_tvalid_hold;
L137  logic   [PKT_CNT_WIDTH-1:0]           in_pkt_cnt;
L138  logic   [PKT_CNT_WIDTH-1:0]           in_pkt_cnt_gray;
L233  logic  [PKT_CNT_WIDTH-1:0]            in_pkt_cnt_gray_sync;
L234  logic  [PKT_CNT_WIDTH-1:0]            out_pkt_cnt;
L235  logic  [PKT_CNT_WIDTH-1:0]            out_pkt_cnt_nxt;
L236  logic  [PKT_CNT_WIDTH-1:0]            out_pkt_cnt_gray_nxt;
L237  logic                                 clear_to_send;
L238  logic                                 packet_available;
L239  logic                                 out_pkt_done;
L240  logic                                 prefetch;
L242  logic wait_latency;
L285        logic [PKT_CNT_WIDTH-1:0] in_pkt_cnt_gray_r;
L337  logic [LATENCY_CNT_WIDTH-1:0] latency_cnt, latency_cnt_sync;
L338  logic [LATENCY_CNT_WIDTH-1:0] latency_offset_in, latency_offset_out;
L340  logic wren_latency;
L341  logic rden_latency;
L342  logic rdval_latency;
L343  logic empty_latency;
L344  logic wait_sop;
L461  logic                                 reg_axis_tlast;
L462  logic   [CENTER_WIDTH-1:0]            reg_axis_tdata;
L463  logic   [(CENTER_WIDTH/8)-1:0]        reg_axis_tkeep;
L464  logic   [CENTER_KEEP_CNT_WIDTH-1:0]   reg_axis_tkcnt;
L465  logic                                 reg_axis_tvalid;
L466  logic   [CENTER_WUSER-1:0]            reg_axis_tuser;
L467  logic                                 reg_axis_tready;
L489  logic   [OUT_DWIDTH-1:0]            w_axis_tx_tdata;
L490  logic                               w_axis_tx_tlast;
L491  logic   [OUT_W_USER-1:0]            w_axis_tx_tuser;
L492  logic   [(OUT_DWIDTH/8)-1:0]        w_axis_tx_tkeep;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv)）

```systemverilog
L200  always_comb begin
L201    gbx_axis_tkcnt = '0;
L202    for (i=0;i<(CENTER_WIDTH/8);i=i+1) begin
L203      if (gbx_axis_tkeep[i]) begin
L204        gbx_axis_tkcnt = i;
L205      end
L206    end
L207  end

L209  assign fifo_din = {gbx_axis_tlast, gbx_axis_tkcnt, gbx_axis_tdata,gbx_axis_tuser};

L210  assign {w_cdc_axis_tlast, cdc_axis_tkcnt, cdc_axis_tdata,cdc_axis_tuser} = fifo_dout;

L211  assign cdc_axis_tlast = (w_cdc_axis_tlast && cdc_axis_tvalid);

L212  assign cdc_axis_tvalid = (fifo_rdval || cdc_tvalid_hold);

L213  assign fifo_wren = gbx_axis_tvalid && gbx_axis_tready;

L215  always_ff @(posedge in_clk) begin
L216    if (in_rst) begin
L217      gbx_axis_tready      <= '0;
L218    end
L219    else begin
L220      gbx_axis_tready <= !fifo_afull || NO_BACKPRESSURE;
L221    end
L222  end

L224  assign o_fifo_aempty = fifo_aempty;

L225  assign o_fifo_afull = fifo_afull;

L226  assign o_fifo_empty = fifo_empty;

L227  assign o_fifo_full = fifo_full;

L245  always_ff @(posedge out_clk) begin
L246    if (out_rst) begin
L247      cdc_tvalid_hold         <= '0;
L248    end
L249    else begin
L250      cdc_tvalid_hold <= cdc_axis_tvalid && !cdc_axis_tready; // Hold tvalid on next cycle
L251    end
L252  end

L259      assign out_pkt_cnt_nxt = out_pkt_cnt + out_pkt_done;

L261      always_ff @(posedge in_clk) begin
L262        if (in_rst) begin
L263          in_pkt_cnt <= '0;
L264        end
L265        else  begin
L266          in_pkt_cnt <= in_pkt_cnt + (fifo_wren && fifo_din[$left(fifo_din)]);
L267        end
L268      end

L272      always_ff @(posedge out_clk) begin
L273        if (out_rst) begin
L274          out_pkt_cnt   <= '0;
L275          clear_to_send <= '0;
L276        end
L277        else begin
L278          out_pkt_cnt   <= out_pkt_cnt_nxt;
L279          clear_to_send <= packet_available;
L280        end
L281      end

L286        assign in_pkt_cnt_gray  = in_pkt_cnt ^ (in_pkt_cnt >> 1);

L287        assign out_pkt_cnt_gray_nxt = out_pkt_cnt_nxt ^ (out_pkt_cnt_nxt >> 1);

L292        always_ff @(posedge in_clk) begin
L293          if (in_rst) begin
L294            in_pkt_cnt_gray_r <= '0;
L295          end
L296          else begin
L297            in_pkt_cnt_gray_r <= in_pkt_cnt_gray;
L298          end
L299        end

L311        assign packet_available = (in_pkt_cnt_gray_sync != out_pkt_cnt_gray_nxt);

L315        assign packet_available = (in_pkt_cnt != out_pkt_cnt_nxt);

L319      assign clear_to_send = 1'b1;

L326  assign out_pkt_done    = cdc_axis_tvalid && cdc_axis_tlast && cdc_axis_tready;

L327  assign fifo_rden       = !fifo_empty && clear_to_send && !wait_latency && prefetch && ((WAIT2SEND) ? !out_pkt_done : '1);

L328  assign prefetch        = (!cdc_tvalid_hold && !cdc_axis_tvalid) || cdc_axis_tready;

L349      assign wren_latency = gbx_axis_tvalid && gbx_axis_tready && wait_sop && (fifo_count != '0); // skip 1st pkt latency calc

L350      assign rden_latency = out_pkt_done && !empty_latency;

L351      assign latency_offset_in = LATENCY_CNT - latency_cnt_sync + fifo_count*LATENCY_CNT_FACTOR;

L353      always_ff @(posedge in_clk) begin
L354        if (in_rst) begin
L355          wait_sop    <= 1'b1;
L356        end
L357        else begin
L358          if (wait_sop && gbx_axis_tvalid && gbx_axis_tready) begin
L359            wait_sop <= 1'b0;
L360          end
L361          else if (gbx_axis_tvalid && gbx_axis_tready && gbx_axis_tlast) begin
L362            wait_sop <= 1'b1;
L363          end
L364        end
L365      end

L367      always_ff @(posedge out_clk) begin
L368        if (out_rst) begin
L369          wait_latency   <= 1'b0;
L370          latency_cnt    <= '0;
L371        end
L372        else begin
L373          if (fifo_empty) begin
L374            wait_latency <= 1'b1;
L375          end
L376          else if (out_pkt_done) begin
L377            wait_latency <= 1'b1;
L378          end
L379          else if (!rdval_latency && (latency_cnt >= LATENCY_CNT)) begin
L380            wait_latency <= 1'b0;
L381          end
L382  
L383          latency_cnt  <= fifo_empty                   ? '0 :                 // 1st pkt
L384                          rdval_latency                ? latency_offset_out : // after 1st pkt
L385                          (latency_cnt >= LATENCY_CNT) ? LATENCY_CNT :
L386                                                         latency_cnt + 8'h1;
L387        end
L388      end

L449        assign latency_cnt_sync = latency_cnt;

L453      assign wait_latency = 1'b0;

L517  always_comb begin
L518    reg_axis_tkeep = '0;
L519    for (j=0;j<(CENTER_WIDTH/8);j=j+1) begin
L520      if (j<=reg_axis_tkcnt) begin
L521        reg_axis_tkeep[j] = 1'b1;
L522      end
L523    end
L524  end

L528  assign o_axis_tx_tdata = o_axis_tx_tvalid ? w_axis_tx_tdata : '0;

L529  assign o_axis_tx_tlast = o_axis_tx_tvalid ? w_axis_tx_tlast : '0;

L530  assign o_axis_tx_tuser = o_axis_tx_tvalid ? w_axis_tx_tuser : '0;

L531  assign o_axis_tx_tkeep = o_axis_tx_tvalid ? w_axis_tx_tkeep : '0;
```

行號連結：[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L200-L207)、[L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L209-L209)、[L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L210-L210)、[L211](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L211-L211)、[L212](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L212-L212)、[L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L213-L213)、[L215](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L215-L222)、[L224](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L224-L224)、[L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L225-L225)、[L226](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L226-L226)、[L227](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L227-L227)、[L245](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L245-L252)、[L259](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L259-L259)、[L261](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L261-L268)、[L272](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L272-L281)、[L286](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L286-L286)、[L287](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L287-L287)、[L292](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L292-L299)、[L311](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L311-L311)、[L315](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L315-L315)、[L319](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L319-L319)、[L326](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L326-L326)、[L327](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L327-L327)、[L328](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L328-L328)、[L349](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L349-L349)、[L350](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L350-L350)、[L351](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L351-L351)、[L353](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L353-L365)、[L367](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L367-L388)、[L449](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L449-L449)、[L453](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L453-L453)、[L517](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L517-L524)、[L528](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L528-L528)、[L529](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L529-L529)、[L530](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L530-L530)、[L531](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L531-L531)

</details>
