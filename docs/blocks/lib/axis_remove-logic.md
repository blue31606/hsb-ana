# `axis_remove`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_remove`](axis_remove.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_remove`](axis_remove.md)。

## 概要

從封包固定位置（`BIT_OFFSET`）移除 `REMOVE_WIDTH` bit（例如 VLAN tag）。輸入資料經 `R_CYCLES` 級暫存（`r_axis_tdata[]`），輸出每拍依 `data_state` 拼接：移除點之前原樣（`S_REG_FILL`），移除點所在那拍把前段接上後段（`S_REG_FIRST`，封裝型用 `S_REG_FIRST_ENCAP`），之後每拍都是「本拍低位 + 上拍高位」往前補齊（`S_REG_STEADY`），封包結束時可能少一拍（`S_REG_LAST` / `S_REG_EMPTY`）。被移除的內容存在 `r_removed_data` 輸出成 `o_removed_data`（例如取出的 VLAN TCI），未致能時清 0。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata` |
| → | `其他（輸出埠）` | `o_removed_data` |
| → | `u_axis_reg` | `tdata` |

### 原始碼

**宣告**

```systemverilog
L77   logic [W_KEEP*2-1:0] tkeep_final;   //tkeep for final 2 cycles
L78   logic [W_KEEP-1:0]   r_tkeep;
L80   logic [D_CNT_WIDTH-1:0] d_cnt;
L81   logic [R_CNT_WIDTH-1:0] r_cnt;
L83   logic                 extra_cycle;
L84   logic                 is_extra_cycle;
L85   logic                 is_fill_first_cycle_remove;
L86   logic                 is_fill_last;
L87   logic                 fill_last_pending;
L88   logic                 capture_removed_data;
L89   logic                 pkt_active;
L90   logic                 pkt_enable;
L91   logic                 effective_enable;
L92   logic                 pending_output;
L94   logic [REMOVE_WIDTH-1:0] r_removed_data;
L95   logic [W_USER-1:0]       r_axis_tuser;
L96   logic [W_KEEP-1:0]       r_axis_tkeep;
L98   logic  axis_tready;
L104  logic [AXI_DWIDTH-1:0] r_axis_tdata [R_CYCLES-1:0];
L105  logic [R_CYCLES*AXI_DWIDTH-1:0] r_axis_tdata_flat;
L154  logic [AXI_DWIDTH-1:0] tdata;
L155  logic                  tvalid;
L156  logic                  tlast;
L157  logic [W_KEEP-1:0]     tkeep;
L158  logic [W_USER-1:0]     tuser;
L171  logic [AXI_DWIDTH-1:0] d_idle;
L172  logic [AXI_DWIDTH-1:0] d_reg_fill;
L173  logic [AXI_DWIDTH-1:0] d_reg;
L174  logic [AXI_DWIDTH-1:0] d_reg_first;
L175  logic [AXI_DWIDTH-1:0] d_reg_first_encap;
L176  logic [AXI_DWIDTH-1:0] d_reg_steady;
L177  logic [AXI_DWIDTH-1:0] d_reg_empty;
L178  logic [AXI_DWIDTH-1:0] d_reg_last;
L277  logic is_last_d_cycle;
L383      logic [AXI_DWIDTH-1:0] reg_tdata;
L384      logic                  reg_tvalid;
L385      logic                  reg_tlast;
L386      logic [W_KEEP-1:0]     reg_tkeep;
L387      logic [W_USER-1:0]     reg_tuser;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv)）

```systemverilog
L108  always_ff @(posedge clk) begin
L109    if (rst) begin
L110      pkt_active <= '0;
L111      pkt_enable <= '0;
L112    end
L113    else begin
L114      if (!pkt_active && i_axis_rx_tvalid) begin
L115        pkt_active <= !(o_axis_rx_tready && i_axis_rx_tlast);
L116        pkt_enable <= i_enable;
L117      end
L118      else if (pkt_active && i_axis_rx_tvalid && o_axis_rx_tready && i_axis_rx_tlast) begin
L119        pkt_active <= '0;
L120      end
L121    end
L122  end

L124  always_ff @(posedge clk) begin
L125    if (rst) begin
L126      r_axis_tdata[0] <= '0;
L127      r_axis_tuser    <= '0;
L128      r_axis_tkeep    <= '0;
L129      for (i = 1; i < R_CYCLES; i = i + 1) begin
L130        r_axis_tdata[i] <= '0;
L131      end
L132    end
L133    else if (axis_tready && i_axis_rx_tvalid) begin
L134      r_axis_tdata[0] <= i_axis_rx_tdata;
L135      r_axis_tuser    <= i_axis_rx_tuser;
L136      r_axis_tkeep    <= i_axis_rx_tkeep;
L137      for (i = 1; i < R_CYCLES; i = i + 1) begin
L138        r_axis_tdata[i] <= r_axis_tdata[i-1];
L139      end
L140    end
L141  end

L143  always_comb begin
L144    for (int k = 0; k < R_CYCLES; k = k + 1) begin
L145      r_axis_tdata_flat[k*AXI_DWIDTH+:AXI_DWIDTH] = r_axis_tdata[R_CYCLES-1-k];
L146    end
L147  end

L182    assign d_idle             = i_axis_rx_tdata;

L184      assign d_reg_fill       = {{VAL_BITS_SECOND_HALF{1'b0}}, r_axis_tdata[0][AXI_DWIDTH-1-:BIT_OFFSET_FIRST_SECOND_HALF], r_axis_tdata[R_CYCLES-1][0+:BIT_OFFSET]};

L186      assign d_reg_fill       = r_axis_tdata[R_CYCLES-1];

L190      assign d_reg_steady     = i_axis_rx_tdata;

L192      assign d_reg_steady     = r_axis_tdata[0][VAL_BITS_SECOND_HALF+:VAL_BITS_NEXT_CYCLE];

L194      assign d_reg_steady     = {i_axis_rx_tdata[0+:VAL_BITS_SECOND_HALF], r_axis_tdata[0][VAL_BITS_SECOND_HALF+:VAL_BITS_NEXT_CYCLE]};

L197    assign d_reg_empty        = r_axis_tdata[R_CYCLES-1];

L198    assign d_reg_last         = {'0,r_axis_tdata[0][VAL_BITS_SECOND_HALF+:VAL_BITS_NEXT_CYCLE]};

L201      assign d_reg_first        = d_reg_steady;

L203      assign d_reg_first        = {i_axis_rx_tdata[BIT_OFFSET_NEXT_CYCLE+:VAL_BITS_SECOND_HALF], r_axis_tdata[R_CYCLES-1][0+:BIT_OFFSET]};

L205      assign d_reg_first = d_reg;

L209      assign d_reg_first_encap  = {i_axis_rx_tdata[0+:VAL_BITS_SECOND_HALF], r_axis_tdata[0][AXI_DWIDTH-1-:BIT_OFFSET_FIRST_SECOND_HALF], r_axis_tdata[R_CYCLES-1][0+:BIT_OFFSET]};

L211      assign d_reg_first_encap = d_reg;

L214    assign d_reg              = (REMOVE_IS_FIRST_CYCLE) ?
L215                                 (REMOVE_IS_ENCAPSULATED) ? d_reg_first_encap : d_reg_first
L216                                : r_axis_tdata[R_CYCLES-1];

L220  always_comb begin
L221    case (data_state)
L222      S_REG_FILL        : tdata = (effective_enable || fill_last_pending) ? d_reg_fill : d_idle;
L223      S_REG             : tdata = d_reg;
L224      S_REG_FIRST       : tdata = d_reg_first;
L225      S_REG_FIRST_ENCAP : tdata = d_reg_first_encap;
L226      S_REG_STEADY      : tdata = d_reg_steady;
L227      S_REG_EMPTY       : tdata = d_reg_empty;
L228      S_REG_LAST        : tdata = (effective_enable || pending_output) ? d_reg_last : d_idle;
L229      default           : tdata = d_reg_fill;
L230    endcase
L231  end

L239      always_ff @(posedge clk) begin
L240        if (rst) begin
L241          r_removed_data <= '0;
L242        end
L243        else if (axis_tready) begin
L244          if (effective_enable && is_fill_first_cycle_remove) begin
L245            r_removed_data <= i_axis_rx_tdata[BIT_OFFSET+:REMOVE_WIDTH];
L246          end else if (capture_removed_data || (REMOVE_IS_FIRST_CYCLE && REMOVE_IS_MULTI_CYCLE && data_state == S_REG && i_axis_rx_tvalid)) begin
L247            r_removed_data <= r_axis_tdata_flat[BIT_OFFSET+:REMOVE_WIDTH];
L248          end else if (!effective_enable)
L249          begin
L250            r_removed_data <= '0;
L251          end
L252        end
L253      end

L256      always_ff @(posedge clk) begin
L257        if (rst) begin
L258          r_removed_data <= '0;
L259        end
L260        else if (axis_tready) begin
L261          if (capture_removed_data || (REMOVE_IS_FIRST_CYCLE && REMOVE_IS_MULTI_CYCLE && data_state == S_REG && i_axis_rx_tvalid)) begin
L262            r_removed_data <= r_axis_tdata_flat[BIT_OFFSET+:REMOVE_WIDTH];
L263          end
L264          else if (!effective_enable)
L265          begin
L266            r_removed_data <= '0;
L267          end
L268        end
L269      end

L279  always_ff @(posedge clk) begin
L280    if (rst) begin
L281      data_state     <= S_REG_FILL;
L282      d_cnt          <= '0;
L283      r_cnt          <= '0;
L284      r_tkeep        <= '0;
L285      is_extra_cycle <= '0;
L286      fill_last_pending <= '0;
L287      capture_removed_data <= '0;
L288    end
L289    else begin
L290      if (!axis_tready) begin
L291        data_state     <= data_state;
L292        d_cnt          <= d_cnt;
L293        r_cnt          <= r_cnt;
L294        r_tkeep        <= r_tkeep;
L295        is_extra_cycle <= is_extra_cycle;
L296        fill_last_pending <= fill_last_pending;
L297        capture_removed_data <= capture_removed_data;
L298      end
L299      else begin
L300        is_extra_cycle <= '0;
L301        fill_last_pending <= '0;
L302        capture_removed_data <= '0;
L303        r_tkeep        <= tkeep_final[W_KEEP+:W_KEEP];
L304        d_cnt          <= '0;
L305        r_cnt          <= '0;
L306        case(data_state)
L307          S_REG_FILL:   begin
L308            if (effective_enable) begin
L309              r_cnt      <= ((r_cnt == R_CYCLES-1) && i_axis_rx_tvalid) ? '0 : r_cnt + (i_axis_rx_tvalid);
L310              fill_last_pending <= is_fill_last;
L311              data_state <= is_fill_last ? S_REG_FILL :
L312                            ((r_cnt == R_CYCLES-1) && (i_axis_rx_tvalid)) ? S_REG : S_REG_FILL;
L313            end else begin
L314              data_state <= S_REG_FILL;
L315            end
L316          end
L317          S_REG: begin
L318            d_cnt      <= (is_last_d_cycle && i_axis_rx_tvalid) ? '0 : d_cnt + (i_axis_rx_tvalid);
L319            data_state <= (is_last_d_cycle && (i_axis_rx_tvalid)) ?
L320                          (REMOVE_IS_FIRST_CYCLE) ? ((i_axis_rx_tlast) ? S_REG_LAST : S_REG_STEADY) :
L321                          (REMOVE_IS_EVEN_START ? S_REG_STEADY : (REMOVE_IS_ENCAPSULATED ? S_REG_FIRST_ENCAP : S_REG_FIRST)) : S_REG;
L322            is_extra_cycle <= REMOVE_IS_FIRST_CYCLE && i_axis_rx_tlast && extra_cycle;
L323            capture_removed_data <= !REMOVE_IS_FIRST_CYCLE && is_last_d_cycle && i_axis_rx_tvalid;
L324          end
L325          S_REG_FIRST: begin
L326            data_state     <= i_axis_rx_tvalid ? S_REG_STEADY : S_REG_FIRST;
L327          end
L328          S_REG_FIRST_ENCAP: begin
L329            data_state     <= i_axis_rx_tvalid ? S_REG_STEADY : S_REG_FIRST_ENCAP;
L330          end
L331          S_REG_STEADY: begin
L332            data_state     <= (i_axis_rx_tvalid && i_axis_rx_tlast) ?
L333                              ((extra_cycle) ? S_REG_LAST : S_REG_FILL) : S_REG_STEADY;
L334            is_extra_cycle <= i_axis_rx_tvalid && i_axis_rx_tlast && extra_cycle;
L335          end
L336          S_REG_LAST: begin
L337            if (effective_enable) begin
L338              r_cnt      <= ((r_cnt == R_CYCLES-1) && i_axis_rx_tvalid) ? '0 : r_cnt + (i_axis_rx_tvalid);
L339              fill_last_pending <= is_fill_last;
L340              data_state <= is_fill_last ? S_REG_FILL :
L341                            ((r_cnt == R_CYCLES-1) && (i_axis_rx_tvalid)) ? S_REG : S_REG_FILL;
L342            end else begin
L343              data_state <= S_REG_FILL;
L344            end
L345          end
L346          default: begin
L347            data_state <= S_REG_FILL;
L348          end
L349        endcase
L350      end
L351    end
L352  end

L354  assign tkeep_final = ({i_axis_rx_tkeep,{W_KEEP{1'b1}}} >> TLAST_VAL_BYTES);

L355  assign extra_cycle = tkeep_final[W_KEEP];

L357  assign is_last_d_cycle = REMOVE_IS_FIRST_CYCLE ? 1'b1 :
L358                           REMOVE_IS_EVEN_START  ? (d_cnt == D_CYCLES-1) :
L359                                                   (d_cnt == D_CYCLES-2);

L360  assign is_fill_first_cycle_remove = ((data_state == S_REG_FILL) || (data_state == S_REG_LAST)) &&
L361                                      (r_cnt == R_CYCLES-1) && i_axis_rx_tvalid;

L363  assign is_fill_last = REMOVE_FITS_IN_FIRST_CYCLE && is_fill_first_cycle_remove && i_axis_rx_tlast;

L365  assign effective_enable = pkt_active ? pkt_enable : i_enable;

L366  assign pending_output = fill_last_pending || is_extra_cycle;

L368  assign tlast  = pending_output     ? 1'b1 :
L369                  !effective_enable ? i_axis_rx_tlast :
L370                                      (i_axis_rx_tlast && !extra_cycle);

L371  assign tvalid = (!effective_enable && i_axis_rx_tvalid && !pending_output) ||
L372                  (effective_enable && i_axis_rx_tvalid && (data_state != S_REG_FILL) && !((data_state==S_REG_LAST) && extra_cycle)) ||
L373                  pending_output || (data_state == S_REG_LAST && is_extra_cycle);

L374  assign tkeep  = fill_last_pending ? (r_axis_tkeep >> TLAST_VAL_BYTES) :
L375                  is_extra_cycle    ? r_tkeep                :
L376                  !effective_enable ? i_axis_rx_tkeep        :
L377                  i_axis_rx_tlast   ? tkeep_final[0+:W_KEEP] : '1;

L378  assign tuser  = (fill_last_pending || is_extra_cycle) ? r_axis_tuser : i_axis_rx_tuser;

L403      assign o_axis_tx_tdata  = reg_tdata;

L404      assign o_axis_tx_tlast  = reg_tlast;

L405      assign o_axis_tx_tvalid = reg_tvalid;

L406      assign o_axis_tx_tkeep  = reg_tkeep;

L407      assign o_axis_tx_tuser  = reg_tuser;

L408      assign o_axis_rx_tready = axis_tready && (effective_enable || !pending_output);

L411      assign o_axis_tx_tdata  = tdata;

L412      assign o_axis_tx_tlast  = tlast;

L413      assign o_axis_tx_tvalid = tvalid;

L414      assign o_axis_tx_tkeep  = tkeep;

L415      assign o_axis_tx_tuser  = tuser;

L416      assign o_axis_rx_tready = axis_tready && (effective_enable || !pending_output);

L417      assign axis_tready      = i_axis_tx_tready;

L421  assign o_removed_data = r_removed_data;

L422  assign o_gated_enable = effective_enable;
```

行號連結：[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L108-L122)、[L124](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L124-L141)、[L143](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L143-L147)、[L182](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L182-L182)、[L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L184-L184)、[L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L186-L186)、[L190](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L190-L190)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L192-L192)、[L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L194-L194)、[L197](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L197-L197)、[L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L198-L198)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L201-L201)、[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L203-L203)、[L205](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L205-L205)、[L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L209-L209)、[L211](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L211-L211)、[L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L214-L216)、[L220](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L220-L231)、[L239](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L239-L253)、[L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L256-L269)、[L279](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L279-L352)、[L354](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L354-L354)、[L355](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L355-L355)、[L357](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L357-L359)、[L360](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L360-L361)、[L363](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L363-L363)、[L365](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L365-L365)、[L366](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L366-L366)、[L368](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L368-L370)、[L371](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L371-L373)、[L374](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L374-L377)、[L378](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L378-L378)、[L403](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L403-L403)、[L404](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L404-L404)、[L405](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L405-L405)、[L406](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L406-L406)、[L407](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L407-L407)、[L408](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L408-L408)、[L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L411-L411)、[L412](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L412-L412)

</details>
