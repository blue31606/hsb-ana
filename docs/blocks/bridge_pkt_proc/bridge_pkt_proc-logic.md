# `bridge_pkt_proc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`bridge_pkt_proc`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`bridge_pkt_proc`](README.md)。

## 概要

bridge 模式的本層邏輯，分四部分。(1) host 端目的地查詢：每個 host 埠封包第一拍時發 `mac_req`，把目的 MAC 送 CAM 查詢（`o_mac_addr`）；CAM 回應前若封包已結束（或是單拍封包）就拉低 `hif_axis_tready` 反壓，等回應（`i_dest_val` 上升）才放行。查到的 `dest_info` 若是廣播，只有 `ctrl_reg[0]` 中該埠允許廣播時才送，否則清 0（丟棄）。(2) 輸出仲裁：sensor 與 host 兩組 rrarb 的授權合成 `gnt_idx`（host 優先覆蓋），`sif_tx_busy` / `hif_tx_busy` 記錄各輸出埠是否正在被一個封包佔用，封包結束（`tx_eop`）時清除；host buffer 讀出時用 `dest_buf_rd_active` 從 `dest_buffer` 取出該包的目的地。(3) PTP 駐留時間（transparent clock）：host 側在收到 Sync 時開始計時 `hif_res_time`，SIF 送出 PTP 封包時停止，乘上 `default_inc` 得到 `hif_correction_val`；SIF 側 `sif_res_time` 對 Delay_Req 做相同處理，結果用來修正 PTP 的 correctionField。(4) `r_sif_gnt` 把 SIF 授權延遲 `IS_PTP_DEL` 拍，對齊 `ptp_del_req_buffer` 的判斷結果；狀態暫存器目前固定為 0。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `ptp_del_req_buffer` | `del_req_dval`、`del_req_val` |
| ← | `dest_buffer` | `dest_empty` |
| ← | `u_rrarb_host` | `hif_gnt` |
| ← | `其他（輸入埠）` | `i_chk_del_req`、`i_dest_info`、`i_ptp_sync_msg` |
| ← | `u_rrarb_sensor` | `sif_gnt`、`sif_gnt_idx` |
| → | `dest_buffer` | `dest_val_reg` |
| → | `u_axis_hif_tx_buffer` | `hif_mux_axis_tuser` |
| → | `o_hif_axis_*（輸出埠）` | `o_hif_axis_tuser` |
| → | `其他（輸出埠）` | `o_mac_addr`、`o_mac_req` |
| → | `ptp_del_req_buffer` | `r_sif_gnt` |
| → | `u_reg_map` | `stat_reg` |

### 原始碼

**宣告**

```systemverilog
L92   logic [($clog2(NUM_HOST)):0] ptp_port;
L103  logic   [ TOTAL_TX-1:0]  clear_to_send;
L104  logic                    is_gnt;
L107  logic [31:0] ctrl_reg [bridge_nctrl];
L108  logic [31:0] stat_reg [bridge_nstat];
L143  logic   [  NUM_HOST-1:0] hif_buf_axis_tvalid;
L144  logic   [AXI_DWIDTH-1:0] hif_buf_axis_tdata [NUM_HOST-1:0];
L145  logic   [  NUM_HOST-1:0] hif_buf_axis_tlast;
L146  logic   [           1:0] hif_buf_axis_tuser [NUM_HOST-1:0];
L147  logic   [KEEP_WIDTH-1:0] hif_buf_axis_tkeep [NUM_HOST-1:0];
L148  logic   [  NUM_HOST-1:0] hif_buf_axis_tready;
L150  logic   [           1:0] sif_mux_axis_tuser [NUM_SENSOR-1:0];
L151  logic   [NUM_SENSOR-1:0] sif_mux_axis_tvalid;
L153  logic   [  NUM_HOST-1:0]  mac_req;
L154  logic   [  TOTAL_TX-1:0]  dest_port [NUM_HOST];
L155  logic   [  TOTAL_TX-1:0]  pkt_active;
L156  logic   [          47:0]  dest_info [NUM_HOST];
L157  logic   [  NUM_HOST-1:0]  dest_buf_rd;
L158  logic   [  NUM_HOST-1:0]  dest_empty;
L159  logic   [  NUM_HOST-1:0]  inp_pkt_active;
L160  logic   [  NUM_HOST-1:0]  hif_axis_tready;
L161  logic   [  NUM_HOST-1:0]  dest_val_reg;
L163  logic [W_RES-1:0] hif_res_time;
L164  logic             hif_res_latch;
L165  logic [63:0]      hif_correction_val;
L166  logic [47:0]      hif_cf;
L167  logic [47:0]      hif_cf_be;  //big endian
L169  logic [HIF_MUX_WIDTH:0]         gnt_idx;
L170  logic [W_SENSOR_IDX-1:0]        sif_gnt_idx;
L171  logic [W_SENSOR_IDX-1:0]        r_sif_gnt_idx [IS_PTP_DEL:0];
L173  logic [NUM_SENSOR-1:0] is_ptp;
L174  logic [NUM_SENSOR-1:0] is_ptp_mac;
L175  logic [NUM_SENSOR-1:0] is_ptp_pkt;
L176  logic [NUM_HOST-1:0]   dest_buf_rd_active;
L177  logic [NUM_HOST-1:0]   hif_tx_buffer_afull;
L178  logic [NUM_SENSOR-1:0] sif_tx_buffer_afull;
L321  logic   [NUM_SENSOR-1:0] sif_buf_axis_tvalid;
L322  logic   [AXI_DWIDTH-1:0] sif_buf_axis_tdata [NUM_SENSOR-1:0];
L323  logic   [NUM_SENSOR-1:0] sif_buf_axis_tlast;
L324  logic   [           1:0] sif_buf_axis_tuser [NUM_SENSOR-1:0];
L325  logic   [KEEP_WIDTH-1:0] sif_buf_axis_tkeep [NUM_SENSOR-1:0];
L326  logic   [NUM_SENSOR-1:0] sif_buf_axis_tready;
L360  logic   [  NUM_HOST-1:0] hif_mux_axis_tlast;
L361  logic   [NUM_SENSOR-1:0] sif_mux_axis_tlast;
L363  logic   [  NUM_HOST-1:0] hif_mux_axis_tvalid;
L364  logic   [AXI_DWIDTH-1:0] hif_mux_axis_tdata [NUM_HOST];
L365  logic   [           1:0] hif_mux_axis_tuser [NUM_HOST];
L366  logic   [KEEP_WIDTH-1:0] hif_mux_axis_tkeep [NUM_HOST];
L367  logic   [  NUM_HOST-1:0] hif_mux_axis_tready;
L369  logic   [AXI_DWIDTH-1:0] sif_mux_axis_tdata [NUM_SENSOR];
L370  logic   [KEEP_WIDTH-1:0] sif_mux_axis_tkeep [NUM_SENSOR];
L372  logic   [NUM_SENSOR-1:0] sif_tx_axis_tvalid;
L373  logic   [AXI_DWIDTH-1:0] sif_tx_axis_tdata [NUM_SENSOR];
L374  logic   [           1:0] sif_tx_axis_tuser [NUM_SENSOR];
L375  logic   [KEEP_WIDTH-1:0] sif_tx_axis_tkeep [NUM_SENSOR];
L376  logic   [NUM_SENSOR-1:0] sif_tx_axis_tlast;
L377  logic   [NUM_SENSOR-1:0] sif_tx_axis_tready;
L379  logic   [SIF_DWIDTH-1:0] w_sif_tx_axis_tdata [NUM_SENSOR];
L380  logic   [W_SIF_KEEP-1:0] w_sif_tx_axis_tkeep [NUM_SENSOR];
L382  logic [TOTAL_TX-1:0] will_rec [TOTAL_TX-1:0];
L384  logic [  NUM_HOST-1:0]  hif_req;
L385  logic [NUM_SENSOR-1:0]  sif_req;
L387  logic [  NUM_HOST-1:0]  hif_gnt;
L388  logic [NUM_SENSOR-1:0]  sif_gnt;
L389  logic [NUM_SENSOR-1:0]  r_sif_gnt [IS_PTP_DEL:0];
L392  logic [   NUM_HOST-1:0] hif_tx_busy;
L393  logic [ NUM_SENSOR-1:0] sif_tx_busy;
L394  logic [   TOTAL_TX-1:0] tx_eop;
L395  logic [  NUM_HOST-1:0]  self_mask [NUM_HOST];
L496  logic [HIF_MUX_WIDTH:0] hif_mux_sel [NUM_HOST];
L497  logic [SIF_MUX_WIDTH:0] sif_mux_sel [NUM_SENSOR];
L499  logic   [  TOTAL_TX-1:0] hif_demux_axis_tvalid;
L500  logic   [AXI_DWIDTH-1:0] hif_demux_axis_tdata [TOTAL_TX-1:0];
L501  logic   [  TOTAL_TX-1:0] hif_demux_axis_tlast;
L502  logic   [           1:0] hif_demux_axis_tuser [TOTAL_TX-1:0];
L503  logic   [KEEP_WIDTH-1:0] hif_demux_axis_tkeep [TOTAL_TX-1:0];
L505  logic   [  TOTAL_TX-1:0] hsif_demux_axis_tvalid;
L506  logic   [AXI_DWIDTH-1:0] hsif_demux_axis_tdata [TOTAL_TX-1:0];
L507  logic   [  TOTAL_TX-1:0] hsif_demux_axis_tlast;
L508  logic   [           1:0] hsif_demux_axis_tuser [TOTAL_TX-1:0];
L509  logic   [KEEP_WIDTH-1:0] hsif_demux_axis_tkeep [TOTAL_TX-1:0];
L618  logic [223:0]          ptp_mask [NUM_SENSOR];
L619  logic [63:0]           sif_correction_val [NUM_SENSOR];
L620  logic [47:0]           sif_cf             [NUM_SENSOR];
L621  logic [47:0]           sif_cf_be          [NUM_SENSOR];
L622  logic [W_RES-1:0]      sif_res_time [NUM_SENSOR];
L623  logic [NUM_SENSOR-1:0] sif_res_latch;
L624  logic [NUM_SENSOR-1:0] del_req_val;
L625  logic                  del_req_dval;
L626  logic                  wr_ptp_fifo;
L627  logic                  rd_ptp_fifo;
L628  logic [NUM_SENSOR-1:0] drop_sif_pkt;
L629  logic [NUM_SENSOR-1:0] w_sif_axis_tready;
L632    logic [11:0] sif_tready_cnt [NUM_SENSOR];
L634    logic [15:0] sif_tready_cnt [NUM_SENSOR];
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv)）

```systemverilog
L93   assign ptp_port = '0;

L110  assign stat_reg[bridge_stat-stat_ofst] = '{default:0};

L228      always_ff @(posedge i_pclk) begin
L229        if (i_prst  ) begin
L230          mac_req   [i]     <= '0;
L231          inp_pkt_active[i] <= '0;
L232          dest_info [i]     <= '0;
L233          dest_val_reg[i]   <= '0;
L234          hif_axis_tready[i]<= '1;
L235        end
L236        else begin
L237          dest_val_reg[i]   <= i_dest_val[i];
L238          if (inp_pkt_active[i]) begin
L239            if ((i_hif_axis_tvalid[i] && i_hif_axis_tlast[i]) || (!hif_axis_tready[i])) begin // End of Packet, or backpressure is enabled (packet already ended)
L240              if (({dest_val_reg[i],i_dest_val[i]} == 2'b10) || (!mac_req[i] && !i_dest_val[i])) begin   // has CAM response
L241                inp_pkt_active[i]  <= '0;
L242                hif_axis_tready[i] <= '1;
L243              end
L244              else begin  // Doesn't have response yet
L245                inp_pkt_active[i]  <= '1;
L246                hif_axis_tready[i] <= '0; // Enable backpressure
L247              end
L248            end
L249            if ({dest_val_reg[i],i_dest_val[i]} == 2'b01) begin  // Cam response
L250              mac_req[i] <= '0;       // Disable request
L251            end
L252          end
L253          else begin
L254            mac_req    [i]  <= i_hif_axis_tvalid[i];
L255            dest_info  [i]  <= (!i_dest_info[i][0]) ? i_dest_info[i] : // Send packet if not broadcast packet
L256                                (ctrl_reg[0][i]    ) ? i_dest_info[i] : // Send packet if broadcast && port is broadcast-able
L257                                                      '0             ; // Drop packet if broadcast && port is non-broadcast-able
L258            inp_pkt_active[i]  <= i_hif_axis_tvalid[i];
L259            hif_axis_tready[i] <= !(i_hif_axis_tlast[i] && i_hif_axis_tvalid[i]); // Backpressure if single beat packet
L260          end
L261        end
L262      end

L264      assign o_hif_axis_tready[i] = hif_axis_tready[i];  // backpressure until current packet has dest info responded to

L266      always_ff @(posedge i_pclk) begin
L267        if (i_prst  ) begin
L268          pkt_active[i+NUM_SENSOR] <= '0;
L269          dest_buf_rd_active[i]    <= '0;
L270        end
L271        else begin
L272          if (pkt_active[i+NUM_SENSOR]) begin
L273            pkt_active[i+NUM_SENSOR] <= !(hif_buf_axis_tvalid[i] && hif_buf_axis_tlast[i]);
L274            dest_buf_rd_active[i]    <= !(hif_buf_axis_tvalid[i] && hif_buf_axis_tlast[i]);
L275          end
L276          else begin
L277            pkt_active [i+NUM_SENSOR] <= hif_buf_axis_tvalid[i] && (gnt_idx == (i+NUM_SENSOR)) && is_gnt;
L278            dest_buf_rd_active[i]     <= (dest_buf_rd_active[i]) ? '1 : !dest_empty[i];
L279          end
L280        end
L281      end

L282      assign clear_to_send[i+NUM_SENSOR] = hif_buf_axis_tvalid[i] && !pkt_active[i+NUM_SENSOR] && dest_buf_rd_active[i];

L283      assign dest_buf_rd[i] = (!dest_buf_rd_active[i] && !dest_empty[i]);

L284      assign hif_buf_axis_tready[i] = pkt_active[i+NUM_SENSOR];

L288  assign o_mac_req  = mac_req;

L289  assign o_mac_addr = dest_info;

L292  always_ff @(posedge i_pclk) begin
L293    if (i_prst) begin
L294      hif_res_time       <= '0;
L295      hif_res_latch      <= '1;
L296      hif_correction_val <= '0;
L297    end
L298    else begin
L299      hif_res_time <= (i_ptp_sync_msg && hif_res_latch)                                                      ? '0                 : // Reset Timer
L300                        hif_res_latch                                                                        ? hif_res_time       : // Stop Timer
L301                                                                                                                hif_res_time + 1'b1;
L302      hif_res_latch <= (sif_mux_axis_tuser[0] == 'd1) && (sif_mux_axis_tvalid[0])                            ? '1                 : // Stop Timer, all SIF receive PTP at same time
L303                        i_ptp_sync_msg                                                                        ? '0                 : // Start Timer
L304                                                                                                                hif_res_latch      ;
L305      hif_correction_val <= hif_res_time * default_inc;
L306    end
L307  end

L309  assign hif_cf = {'0,hif_correction_val[W_FRAC_NS+:W_NS_RES]};

L313      assign hif_cf_be[i*8+:8] = hif_cf[(6-1-i)*8+:8];

L330      always_ff @(posedge i_pclk) begin
L331        if (i_prst  ) begin
L332          pkt_active[i]          <= '0;
L333          clear_to_send[i]       <= '0;
L334        end
L335        else begin
L336          if (pkt_active[i]) begin
L337            pkt_active[i]          <= !(sif_buf_axis_tvalid[i] && sif_buf_axis_tlast[i]);
L338            clear_to_send[i]       <= '0;
L339          end
L340          else begin
L341            pkt_active [i]         <= sif_buf_axis_tvalid[i] && (gnt_idx == i) && is_gnt;
L342            clear_to_send[i]       <= sif_buf_axis_tvalid[i];
L343          end
L344        end
L345      end

L346      assign sif_buf_axis_tready[i] = pkt_active[i];

L350  assign sif_buf_axis_tvalid  = i_sif_axis_tvalid;

L351  assign sif_buf_axis_tdata   = i_sif_axis_tdata ;

L352  assign sif_buf_axis_tlast   = i_sif_axis_tlast ;

L353  assign sif_buf_axis_tuser   = '{default:0}     ;

L354  assign sif_buf_axis_tkeep   = i_sif_axis_tkeep ;

L355  assign o_sif_axis_tready    = sif_buf_axis_tready;

L410      assign will_rec[i+NUM_SENSOR][0+:NUM_SENSOR]        = dest_port[i][0+:NUM_SENSOR];

L411      assign self_mask[i]                                 = '0 | (1'b1 << i); // Mask to not loopback to self

L412      assign will_rec[i+NUM_SENSOR][NUM_SENSOR+:NUM_HOST] = (dest_port[i][NUM_SENSOR+:NUM_HOST] & ctrl_reg[(i*2)+1][0+:NUM_HOST] & ~self_mask[i]);               // TX path will receive if the dest port is enabled and it is subscribed, and not itself

L413      assign hif_req[i]                                   = clear_to_send[i+NUM_SENSOR] && (&(~(will_rec[i+NUM_SENSOR] & ({hif_tx_busy,sif_tx_busy} | {hif_tx_buffer_afull,sif_tx_buffer_afull}))));     // RX path can send if every path that will be sent is not busy

L428  always_comb begin
L429    gnt_idx = sif_gnt_idx;
L430    for (int i = 0; i < NUM_HOST; i++) begin
L431      if (hif_gnt[i]) begin
L432        gnt_idx = i+NUM_SENSOR;
L433      end
L434    end
L435  end

L439      assign is_ptp[i] = is_ptp_pkt[i];

L440      assign is_ptp_mac[i] = i_sif_axis_tvalid[i] && (i_sif_axis_tdata[i][47:0] == PTP_FW_MULTI_ADDR);

L441      always_ff @(posedge i_pclk) begin
L442        if (i_prst) begin
L443          is_ptp_pkt[i] <= 1'b0;
L444        end
L445        else begin
L446          if (i_sif_axis_tvalid[i] && i_sif_axis_tlast[i] && o_sif_axis_tready[i]) begin
L447            is_ptp_pkt[i] <= 1'b0;
L448          end
L449          else if (is_ptp_mac[i]) begin
L450            is_ptp_pkt[i] <= 1'b1;
L451          end
L452        end
L453      end

L459      assign will_rec[i][0+:NUM_SENSOR]  = '0;

L461        assign will_rec[i][NUM_SENSOR+j] = (ctrl_reg[0][j] && is_ptp[i]) ||            // TX path will receive if it is ptp and host is broadcast port
L462                                           (ctrl_reg[(j*2)+2][i] && ~is_ptp[i]);       // TX path will receive if is subscribed and not ptp

L465      assign sif_req[i]                  = clear_to_send[i] && (&(~(will_rec[i] & ({hif_tx_busy,sif_tx_busy} | {hif_tx_buffer_afull,sif_tx_buffer_afull}))));

L469  always_ff @(posedge i_pclk) begin
L470    if (i_prst) begin
L471      sif_tx_busy   <= '0;
L472      hif_tx_busy   <= '0;
L473      r_sif_gnt_idx <= '{default:0};
L474      r_sif_gnt     <= '{default:0};
L475    end
L476    else begin
L477      if (is_gnt) begin
L478        {hif_tx_busy,sif_tx_busy} <= ((({hif_tx_busy,sif_tx_busy}) & ~tx_eop) | will_rec[gnt_idx]); // tx_eop should never collide with will_rec
L479      end
L480      else begin
L481        {hif_tx_busy,sif_tx_busy} <= (({hif_tx_busy,sif_tx_busy}) & ~tx_eop);
L482      end
L483      r_sif_gnt_idx     <= {r_sif_gnt_idx[IS_PTP_DEL-1:0],sif_gnt_idx};
L484      r_sif_gnt         <= {r_sif_gnt[IS_PTP_DEL-1:0],sif_gnt};
L485    end
L486  end

L488  assign tx_eop = {hif_mux_axis_tlast,sif_mux_axis_tlast} & {hif_mux_axis_tvalid,sif_mux_axis_tvalid};

L489  assign is_gnt = (hif_gnt || sif_gnt);

L514      always_ff @(posedge i_pclk) begin
L515        if (i_prst) begin
L516          sif_mux_sel[i] <= '0;
L517        end
L518        else begin
L519          if (is_gnt && will_rec[gnt_idx][i]) begin
L520            sif_mux_sel[i] <= gnt_idx;
L521          end
L522        end
L523      end

L529      always_ff @(posedge i_pclk) begin
L530        if (i_prst) begin
L531          hif_mux_sel[i] <= '0;
L532        end
L533        else begin
L534          if (is_gnt && will_rec[gnt_idx][i+NUM_SENSOR]) begin
L535            hif_mux_sel[i] <= gnt_idx;
L536          end
L537        end
L538      end

L542  assign hsif_demux_axis_tvalid = {hif_buf_axis_tvalid,sif_buf_axis_tvalid};

L543  assign hsif_demux_axis_tdata  = {hif_buf_axis_tdata ,sif_buf_axis_tdata };

L544  assign hsif_demux_axis_tlast  = {hif_buf_axis_tlast ,sif_buf_axis_tlast };

L545  assign hsif_demux_axis_tuser  = {hif_buf_axis_tuser ,sif_buf_axis_tuser };

L546  assign hsif_demux_axis_tkeep  = {hif_buf_axis_tkeep ,sif_buf_axis_tkeep };

L548  assign hif_demux_axis_tvalid [NUM_SENSOR+:NUM_HOST] = hif_buf_axis_tvalid;

L549  assign hif_demux_axis_tdata  [NUM_SENSOR+:NUM_HOST] = hif_buf_axis_tdata ;

L550  assign hif_demux_axis_tlast  [NUM_SENSOR+:NUM_HOST] = hif_buf_axis_tlast ;

L551  assign hif_demux_axis_tuser  [NUM_SENSOR+:NUM_HOST] = hif_buf_axis_tuser ;

L552  assign hif_demux_axis_tkeep  [NUM_SENSOR+:NUM_HOST] = hif_buf_axis_tkeep ;

L554  assign hif_demux_axis_tvalid [0+:NUM_SENSOR]        = '{default:0};

L555  assign hif_demux_axis_tdata  [0+:NUM_SENSOR]        = '{default:0};

L556  assign hif_demux_axis_tlast  [0+:NUM_SENSOR]        = '{default:0};

L557  assign hif_demux_axis_tuser  [0+:NUM_SENSOR]        = '{default:0};

L558  assign hif_demux_axis_tkeep  [0+:NUM_SENSOR]        = '{default:0};

L569      assign hif_mux_axis_tvalid[i] = hsif_demux_axis_tvalid[hif_mux_sel[i]] && hif_tx_busy[i];

L570      assign hif_mux_axis_tdata [i] = hsif_demux_axis_tdata [hif_mux_sel[i]];

L571      assign hif_mux_axis_tlast [i] = hsif_demux_axis_tlast [hif_mux_sel[i]];

L572      assign hif_mux_axis_tuser [i] = '0;

L573      assign hif_mux_axis_tkeep [i] = hsif_demux_axis_tkeep [hif_mux_sel[i]];

L605      assign o_hif_axis_tuser[i] = 'd0;

L640      assign sif_mux_axis_tvalid[i] = hif_demux_axis_tvalid[sif_mux_sel[i]] && sif_tx_busy[i];

L641      assign sif_mux_axis_tdata [i] = hif_demux_axis_tdata [sif_mux_sel[i]];

L642      assign sif_mux_axis_tlast [i] = hif_demux_axis_tlast [sif_mux_sel[i]] && sif_tx_busy[i];

L643      assign sif_mux_axis_tuser [i] = hif_demux_axis_tuser [sif_mux_sel[i]];

L644      assign sif_mux_axis_tkeep [i] = hif_demux_axis_tkeep [sif_mux_sel[i]];

L701      assign o_sif_axis_tdata [i] = {'0,w_sif_tx_axis_tdata [i][0+:W_SIF_TX[i]]};

L702      assign o_sif_axis_tkeep [i] = {'0,w_sif_tx_axis_tkeep [i][0+:W_SIF_TX[i]/8]};

L703      assign w_sif_axis_tready[i] = drop_sif_pkt[i] ? '1 : i_sif_axis_tready[i];

L705      always_ff @(posedge i_sif_clk[i]) begin
L706        if (i_sif_rst[i]) begin
L707          sif_tready_cnt[i] <= '1;
L708          drop_sif_pkt[i]   <= '1;
L709        end
L710        else begin
L711          drop_sif_pkt[i] <= (sif_tready_cnt[i] == '1);
L712          if (!i_sif_axis_tready[i] && o_sif_axis_tvalid[i]) begin
L713            if (sif_tready_cnt[i] == '1) begin
L714              sif_tready_cnt[i] <= '1;
L715            end
L716            else begin
L717              sif_tready_cnt[i] <= sif_tready_cnt[i] + 1;
L718            end
L719          end
L720          else begin
L721            sif_tready_cnt[i] <= '0;
L722          end
L723        end
L724      end
```

（只列前 300 行，其餘見原始檔。）

行號連結：[L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L93-L93)、[L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L110-L110)、[L228](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L228-L262)、[L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L264-L264)、[L266](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L266-L281)、[L282](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L282-L282)、[L283](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L283-L283)、[L284](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L284-L284)、[L288](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L288-L288)、[L289](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L289-L289)、[L292](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L292-L307)、[L309](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L309-L309)、[L313](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L313-L313)、[L330](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L330-L345)、[L346](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L346-L346)、[L350](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L350-L350)、[L351](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L351-L351)、[L352](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L352-L352)、[L353](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L353-L353)、[L354](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L354-L354)、[L355](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L355-L355)、[L410](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L410-L410)、[L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L411-L411)、[L412](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L412-L412)、[L413](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L413-L413)、[L428](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L428-L435)、[L439](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L439-L439)、[L440](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L440-L440)、[L441](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L441-L453)、[L459](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L459-L459)、[L461](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L461-L462)、[L465](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L465-L465)、[L469](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L469-L486)、[L488](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L488-L488)、[L489](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L489-L489)、[L514](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L514-L523)、[L529](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L529-L538)、[L542](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L542-L542)、[L543](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L543-L543)、[L544](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L544-L544)

</details>
