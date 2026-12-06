# `axis_insert`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](../eth_pkt/README.md) › [`axis_insert`](axis_insert.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_insert`](axis_insert.md)。

## 概要

在封包的固定位置（`BIT_OFFSET`）插入 `i_insert_data`。上一拍資料存在 `r_axis_tdata`，輸出每拍依 `data_state` 選一種拼法：`S_DATA` 原樣通過；`S_DATA_INSERT` 是插入點所在的那拍（插入值的前段接在原資料前 `BIT_OFFSET` bit 之後）；插入值很長時 `S_INSERT_FULL` 送整拍插入值、`S_INSERT_LAST` 送插入值的尾段接新資料；之後原資料整體往後錯位，用 `S_REG_DATA`（本拍低位接上拍高位）拼接；插入值完全落在一拍內時用 `S_DATA_INSERT_DATA`（原資料-插入值-原資料）。未致能（`effective_enable` 為 0）時整包原樣通過。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata` |
| ← | `其他（輸入埠）` | `i_insert_data` |
| → | `o_axis_tx_*（輸出埠）` | `o_axis_tx_tdata` |

### 原始碼

**宣告**

```systemverilog
L73   logic [W_KEEP*2-1:0] tkeep_final;   //tkeep for final 2 cycles
L74   logic [W_KEEP-1:0]   r_tkeep;
L76   logic [D_CNT_WIDTH-1:0] d_cnt;
L77   logic [I_CNT_WIDTH-1:0] i_cnt;
L79   logic                 extra_cycle;
L80   logic                 is_extra_cycle;
L81   logic                 is_full_cycle;
L82   logic                 pkt_active;
L83   logic                 pkt_enable;
L84   logic                 effective_enable;
L90   logic [AXI_DWIDTH-1:0] r_axis_tdata;
L122  logic [AXI_DWIDTH-1:0] tdata;
L123  logic                  tvalid;
L124  logic                  tlast;
L125  logic [W_KEEP-1:0]     tkeep;
L126  logic                  tuser;
L141  logic [AXI_DWIDTH-1:0] d_data;
L142  logic [AXI_DWIDTH-1:0] d_data_insert;
L143  logic [AXI_DWIDTH-1:0] d_insert_full;
L144  logic [AXI_DWIDTH-1:0] d_insert_last;
L145  logic [AXI_DWIDTH-1:0] d_insert_data;
L146  logic [AXI_DWIDTH-1:0] d_reg_data;
L147  logic [AXI_DWIDTH-1:0] d_reg_pad;
L148  logic [AXI_DWIDTH-1:0] d_data_insert_data;
L217  logic is_last_d_cycle;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv)）

```systemverilog
L92   always_ff @(posedge clk) begin
L93     if (rst) begin
L94       pkt_active <= '0;
L95       pkt_enable <= '0;
L96     end
L97     else begin
L98       if (!pkt_active && i_axis_rx_tvalid) begin
L99         pkt_active <= !(o_axis_rx_tready && i_axis_rx_tlast);
L100        pkt_enable <= i_enable;
L101      end
L102      else if (pkt_active && i_axis_rx_tvalid && o_axis_rx_tready && i_axis_rx_tlast) begin
L103        pkt_active <= '0;
L104      end
L105    end
L106  end

L108  always_ff @(posedge clk) begin
L109    if (rst) begin
L110      r_axis_tdata <= '0;
L111    end
L112    else if (o_axis_rx_tready) begin
L113      r_axis_tdata <= i_axis_rx_tdata;
L114    end
L115  end

L153      assign d_reg_data       = r_axis_tdata;

L155      assign d_reg_data       = {i_axis_rx_tdata[OFFSET_NEXT_CYCLE-1:0], r_axis_tdata[AXI_DWIDTH-1:OFFSET_NEXT_CYCLE]};

L157    assign d_reg_pad          = {'0, r_axis_tdata[AXI_DWIDTH-1:OFFSET_NEXT_CYCLE]};

L160      assign d_data_insert = {i_insert_data[VAL_BITS-1:0], i_axis_rx_tdata[BIT_OFFSET-1:0]};

L162      assign d_data_insert = d_data;

L166      assign d_insert_data = {i_axis_rx_tdata[LAST_BITS-1:0], i_insert_data[INSERT_WIDTH-1-:LAST_BITS]};

L168      assign d_insert_data = d_data;

L172      assign d_insert_full = {i_insert_data[VAL_BITS+(i_cnt*AXI_DWIDTH)+:AXI_DWIDTH]};

L174      assign d_insert_full = d_data;

L178      assign d_insert_last = {i_axis_rx_tdata[LAST_BITS-1:0], i_insert_data[INSERT_WIDTH-1-:LAST_BITS]};

L180      assign d_insert_last = d_data;

L184      assign d_data_insert_data = {i_axis_rx_tdata[AXI_DWIDTH-INSERT_WIDTH-1:BIT_OFFSET],i_insert_data,i_axis_rx_tdata[BIT_OFFSET-1:0]};

L186      assign d_data_insert_data = d_data;

L189    assign d_data             = (!effective_enable) ? i_axis_rx_tdata :
L190                                (INSERT_IS_FIRST_CYCLE) ?
L191                                  (INSERT_IS_ENCAPSULATED) ? d_data_insert_data : d_data_insert
L192                                : i_axis_rx_tdata;

L196  always_comb begin
L197    case (data_state)
L198      S_DATA             : tdata = d_data;
L199      S_DATA_INSERT      : tdata = d_data_insert;
L200      S_INSERT_FULL      : tdata = d_insert_full;
L201      S_INSERT_LAST      : tdata = d_insert_last;
L202      S_INSERT_DATA      : tdata = d_insert_data;
L203      S_REG_DATA         : tdata = d_reg_data;
L204      S_REG_PAD          : tdata = d_reg_pad;
L205      S_DATA_INSERT_DATA : tdata = d_data_insert_data;
L206      default            : tdata = i_axis_rx_tdata;
L207    endcase
L208  end

L219  always_ff @(posedge clk) begin
L220    if (rst) begin
L221      data_state     <= S_DATA;
L222      d_cnt          <= '0;
L223      i_cnt          <= '0;
L224      r_tkeep        <= '0;
L225      is_extra_cycle <= '0;
L226      is_full_cycle  <= '0;
L227    end
L228    else begin
L229      if (!i_axis_tx_tready) begin
L230        data_state     <= data_state;
L231        d_cnt          <= d_cnt;
L232        i_cnt          <= i_cnt;
L233        r_tkeep        <= r_tkeep;
L234        is_extra_cycle <= is_extra_cycle;
L235        is_full_cycle  <= is_full_cycle;
L236      end
L237      else begin
L238        is_extra_cycle <= '0;
L239        is_full_cycle  <= '0;
L240        d_cnt          <= '0;
L241        i_cnt          <= '0;
L242        r_tkeep        <= tkeep_final[W_KEEP+:W_KEEP];
L243        case(data_state)
L244          S_DATA:   begin
L245            if (effective_enable) begin
L246              d_cnt         <= (is_last_d_cycle && i_axis_rx_tvalid) ? '0 : d_cnt + (i_axis_rx_tvalid);
L247              is_full_cycle <= is_last_d_cycle && i_axis_rx_tvalid && INSERT_IS_MULTI_CYCLE && INSERT_IS_EVEN_START;
L248              is_extra_cycle <= is_last_d_cycle && i_axis_rx_tvalid && INSERT_IS_FIRST_CYCLE &&
L249                                (INSERT_IS_EVEN_FILL || INSERT_IS_ENCAPSULATED) && i_axis_rx_tlast && extra_cycle;
L250              data_state    <= (is_last_d_cycle && i_axis_rx_tvalid) ?
L251                                (INSERT_IS_FIRST_CYCLE) ?
L252                                        (INSERT_IS_MULTI_CYCLE)                         ? S_INSERT_FULL :
L253                                        (INSERT_IS_EVEN_FILL || INSERT_IS_ENCAPSULATED) ?
L254                                          (i_axis_rx_tlast) ? ((extra_cycle) ? S_REG_PAD : S_DATA) : S_REG_DATA :
L255                                          S_INSERT_LAST :
L256                                (INSERT_IS_EVEN_START)  ? (INSERT_IS_MULTI_CYCLE ? S_INSERT_FULL : S_INSERT_DATA) :
L257                                (INSERT_IS_ENCAPSULATED ? S_DATA_INSERT_DATA : S_DATA_INSERT)
L258                                                : S_DATA;
L259            end
L260          end
L261          S_DATA_INSERT: begin
L262            is_full_cycle <= i_axis_rx_tvalid && INSERT_IS_MULTI_CYCLE;
L263            data_state    <= !i_axis_rx_tvalid ? S_DATA_INSERT :
L264                             (INSERT_IS_MULTI_CYCLE) ? S_INSERT_FULL :
L265                             (!INSERT_IS_EVEN_FILL) ? S_INSERT_LAST : S_REG_DATA;
L266          end
L267          S_INSERT_FULL: begin
L268            is_full_cycle <= !(i_cnt == I_CYCLES-2);
L269            i_cnt         <= (i_cnt == I_CYCLES-2) ? '0 : i_cnt + 1;
L270            data_state    <= (i_cnt == I_CYCLES-2) ?
L271                              (INSERT_IS_EVEN_START) ? S_INSERT_DATA :
L272                              (INSERT_IS_EVEN_FILL)  ? S_REG_DATA    : S_INSERT_LAST :
L273                                                      S_INSERT_FULL;
L274          end
L275          S_INSERT_DATA: begin
L276            data_state <= S_REG_DATA;
L277          end
L278          S_INSERT_LAST: begin
L279            data_state <= S_REG_DATA;
L280          end
L281          S_REG_DATA: begin
L282            data_state     <= (i_axis_rx_tlast) ? ((extra_cycle) ? S_REG_PAD : S_DATA) : S_REG_DATA;
L283            is_extra_cycle <= i_axis_rx_tlast && extra_cycle;
L284          end
L285          S_REG_PAD: begin
L286            data_state <= S_DATA;
L287          end
L288          S_DATA_INSERT_DATA: begin
L289            data_state <= (i_axis_rx_tvalid) ? S_REG_DATA : S_DATA_INSERT_DATA;
L290          end
L291          default: begin
L292            data_state <= S_DATA;
L293          end
L294        endcase
L295      end
L296    end
L297  end

L299  assign tkeep_final = (TKEEP_ADD | (i_axis_rx_tkeep << TLAST_VAL_BYTES));

L300  assign extra_cycle = tkeep_final[W_KEEP];

L302  assign is_last_d_cycle = INSERT_IS_FIRST_CYCLE ? 1'b1 :
L303                           INSERT_IS_EVEN_START  ? (d_cnt == D_CYCLES-1) :
L304                                                   (d_cnt == D_CYCLES-2);

L305  assign effective_enable = pkt_active ? pkt_enable : i_enable;

L307  assign tlast  = is_extra_cycle  ? 1'b1 :
L308                  !effective_enable ? i_axis_rx_tlast :
L309                                    (i_axis_rx_tlast && !extra_cycle);

L311  assign tvalid = i_axis_rx_tvalid || is_extra_cycle;

L312  assign tkeep  = is_extra_cycle  ? r_tkeep                :
L313                  !effective_enable ? i_axis_rx_tkeep      :
L314                  i_axis_rx_tlast ? tkeep_final[0+:W_KEEP] : '1;

L315  assign tuser  = i_axis_rx_tuser;

L317  assign o_axis_tx_tdata  = tdata;

L318  assign o_axis_tx_tlast  = tlast;

L319  assign o_axis_tx_tvalid = tvalid;

L320  assign o_axis_tx_tkeep  = tkeep;

L321  assign o_axis_tx_tuser  = tuser;

L322  assign o_axis_rx_tready = i_axis_tx_tready && !is_extra_cycle && !is_full_cycle;
```

行號連結：[L92](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L92-L106)、[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L108-L115)、[L153](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L153-L153)、[L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L155-L155)、[L157](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L157-L157)、[L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L160-L160)、[L162](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L162-L162)、[L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L166-L166)、[L168](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L168-L168)、[L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L172-L172)、[L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L174-L174)、[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L178-L178)、[L180](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L180-L180)、[L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L184-L184)、[L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L186-L186)、[L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L189-L192)、[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L196-L208)、[L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L219-L297)、[L299](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L299-L299)、[L300](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L300-L300)、[L302](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L302-L304)、[L305](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L305-L305)、[L307](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L307-L309)、[L311](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L311-L311)、[L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L312-L314)、[L315](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L315-L315)、[L317](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L317-L317)、[L318](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L318-L318)、[L319](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L319-L319)、[L320](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L320-L320)、[L321](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L321-L321)、[L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L322-L322)

</details>
