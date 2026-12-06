# `ecb_rdwr_ctrl`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ecb_rdwr_ctrl`](ecb_rdwr_ctrl.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`ecb_rdwr_ctrl`](ecb_rdwr_ctrl.md)。

## 概要

ECB（Ethernet Control Bus）命令的解碼與執行：host 用 UDP（或 RoCE WRITE）封包送來「APB 位址 + 資料」對，FPGA 逐對執行 APB 讀寫，再回一個回應封包。(1) header 解碼（DCD_HDR）：逐 byte 計數，取出 host 的 MAC（byte 6–11）、IP（26–29）、UDP port（34–37，ECB 與 RoCE 兩種情況下 host / device 的 port 方向相反）、UDP 長度（38–39），以及 ECB 命令、旗標、序號（一般 ECB 在 byte 42–45，RoCE 封裝在 54–57，因為前面多了 BTH）。由 UDP 長度扣掉 header 算出這個封包帶幾對位址 / 資料（`total_pairs`）。(2) DCD_CHK_HDR 檢查命令與序號：序號不連續或命令不合法時不執行，直接回錯誤回應（DCD_FLUSH 丟掉其餘資料）；正確則記下序號。(3) DCD_DATA 每 8 byte 取一對：前 4 byte 是 `cmd_addr`、後 4 byte 是寫入資料 `cmd_dout`；DCD_WAIT 透過 `u_apb_ctrl_sync` 發 `apb_send_cmd` 跨到 APB 時脈執行，等 `apb_cmd_done` 回來；DCD_WAIT_STATUS 看是否出錯，若是區塊命令（`ecb_block`）且還有下一對就繼續，否則觸發回應。(4) 回應：`ecb_to_axis_roce_hdr`（RoCE 時）與 `ecb_to_axis_rdresp` 組出回應封包，讀命令帶回讀到的資料 `cmd_rddata`；APB 的讀值也經 `u_axis_buffer` 暫存。輸出的 host MAC / IP / port 與 `o_pld_len` 用來填回應封包的 header。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_apb_stat_sync` | `apb_cmd_done_sync`、`cmd_err_sync` |
| ← | `u_apb_ctrl_sync` | `apb_send_cmd_sync` |
| ← | `i_axis_*（輸入埠）` | `i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| ← | `ecb_to_axis_rdresp` | `resp_vec_is_busy`、`vec_axis_tlast`、`vec_axis_tvalid` |
| ← | `ecb_to_axis_roce_hdr` | `roce_axis_tlast`、`roce_axis_tvalid`、`roce_hdr_is_busy` |
| ← | `u_axis_buffer` | `rsp_axis_tlast`、`rsp_axis_tvalid` |
| → | `u_axis_buffer` | `apb_axis_tlast`、`apb_axis_tvalid` |
| → | `u_apb_stat_sync` | `apb_cmd_done`、`cmd_err` |
| → | `u_apb_ctrl_sync` | `apb_send_cmd` |
| → | `u_cmd_addr_sync` | `cmd_addr` |
| → | `u_rddata_sync` | `cmd_rddata` |
| → | `ecb_to_axis_roce_hdr` | `ecb_is_roce`、`resp_trigger` |
| → | `其他（輸出埠）` | `o_axis_is_roce`、`o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port`、`o_pld_len` |
| → | `o_axis_*（輸出埠）` | `o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| → | `ecb_to_axis_rdresp` | `resp_data`、`resp_trigger` |
| → | `u_reg_map` | `stat_reg` |

### 原始碼

**宣告**

```systemverilog
L65   logic [31:0] ctrl_reg [ecb_nctrl];
L66   logic [31:0] stat_reg [ecb_nstat];
L70   logic [63:0] roce_vaddr;
L71   logic [31:0] roce_rkey;
L72   logic [15:0] roce_pkey;
L73   logic [23:0] roce_dest_qp;
L104  logic [7:0]   ecb_cmd;
L105  logic [7:0]   ecb_flags;
L106  logic [15:0]  ecb_seq;
L108  logic [7:0]   roce_opcode;
L110  logic [15:0]  udp_len;
L112  logic [5:0]   byte_cnt;
L113  logic [7:0]   data_cnt;
L114  logic         tready;
L116  logic [31:0] cmd_addr        /* synthesis syn_keep=1 nomerge=""*/;
L117  logic [31:0] cmd_addr_sync   /* synthesis syn_keep=1 nomerge=""*/;
L118  logic [31:0] cmd_dout;
L120  logic   [8:0]  num_pairs;
L121  logic   [8:0]  total_pairs;
L122  logic          response_sent;
L123  logic          drop_packet;
L125  logic                                       ecb_wr;
L126  logic                                       ecb_rd;
L127  logic                                       ecb_block;
L128  logic                                       cmd_wren;
L129  logic                                       cmd_en;
L130  logic                                       cmd_err;
L137  logic decode_data;
L138  logic decode_flush;
L139  logic decode_done;
L140  logic decode_start;
L141  logic decode_last;
L142  logic decode_tlast_seen;
L143  logic hdr_tlast;
L145  logic ecb_error;
L146  logic r_ecb_error;
L147  logic [15:0] prev_seq_num_latch;
L148  logic [15:0] seq_num_latch;
L149  logic apb_cmd_done;
L150  logic apb_cmd_done_sync;
L151  logic cmd_err_sync;
L153  logic ecb_seq_chk_error_latched;
L154  logic ecb_seq_chk_error;
L156  logic apb_send_cmd;
L157  logic apb_send_cmd_sync;
L159  logic ecb_cmd_error;
L160  logic ecb_flag_error;
L161  logic ecb_addr_error;
L162  logic [7:0] ecb_cmd_code;
L163  logic resp_vec_is_busy;
L165  logic [31:0] cmd_rddata;
L166  logic [31:0] cmd_rddata_sync;
L168  logic [7:0] ecb_resp_code;
L170  logic [W_USER-1:0] tuser;
L172  logic ecb_is_roce;
L173  logic resp_trigger;
L174  logic   [2:0]  apb_cnt;
L176  logic [RESP_WIDTH*8-1:0] resp_data;
L179  logic          apb_axis_tlast;
L180  logic   [63:0] apb_axis_tdata;
L181  logic          apb_axis_tvalid;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv)）

```systemverilog
L68   assign stat_reg[ecb_stat-stat_ofst] = '{default:0};

L93   assign roce_vaddr   = {ctrl_reg[ecb_addr_msb][31:0], ctrl_reg[ecb_addr_lsb][31:0]};

L94   assign roce_rkey    = ctrl_reg[ecb_rkey][31:0];

L95   assign roce_pkey    = ctrl_reg[ecb_pkey][15:0];

L96   assign roce_dest_qp = ctrl_reg[ecb_dest_qp][23:0];

L132  assign ecb_wr             = ((ecb_cmd == WR_DWORD) || (ecb_cmd == WR_BLOCK));

L133  assign ecb_rd             = ((ecb_cmd == RD_DWORD) || (ecb_cmd == RD_BLOCK));

L134  assign ecb_block          = ((ecb_cmd == WR_BLOCK) || (ecb_cmd == RD_BLOCK));

L183  assign decode_data = (decode_state == DCD_DATA);

L184  assign decode_flush = (decode_state == DCD_FLUSH);

L185  assign hdr_tlast = i_axis_tlast && (i_axis_tvalid[0] || i_axis_tvalid[1]);

L188  always_ff @(posedge i_pclk) begin
L189    if (i_prst) begin
L190      o_host_mac_addr <= '0;
L191      o_host_ip_addr  <= '0;
L192      o_host_udp_port <= '0;
L193      o_dev_udp_port  <= '0;
L194      ecb_cmd         <= '0;
L195      ecb_flags       <= '0;
L196      ecb_seq         <= '0;
L197      tuser           <= '0;
L198      udp_len         <= '0;
L199      total_pairs     <= '0;
L200      roce_opcode     <= '0;
L201    end
L202    else begin
L203      total_pairs <= (ecb_is_roce) ? (udp_len-'d38)>>3 : (udp_len-'d22)>>3; // UDP header + RoCE header + ICRC + 1 pair
L204      if (decode_state == DCD_HDR) begin
L205        tuser           <= i_axis_tuser;
L206        case(byte_cnt)
L207          'd06: o_host_mac_addr[5*8+:8]   <= i_axis_tdata;
L208          'd07: o_host_mac_addr[4*8+:8]   <= i_axis_tdata;
L209          'd08: o_host_mac_addr[3*8+:8]   <= i_axis_tdata;
L210          'd09: o_host_mac_addr[2*8+:8]   <= i_axis_tdata;
L211          'd10: o_host_mac_addr[1*8+:8]   <= i_axis_tdata;
L212          'd11: o_host_mac_addr[0*8+:8]   <= i_axis_tdata;
L213          'd26: o_host_ip_addr [3*8+:8]   <= i_axis_tdata;
L214          'd27: o_host_ip_addr [2*8+:8]   <= i_axis_tdata;
L215          'd28: o_host_ip_addr [1*8+:8]   <= i_axis_tdata;
L216          'd29: o_host_ip_addr [0*8+:8]   <= i_axis_tdata;
L217          'd34: begin // Switch UDP port for host and FPGA in ECB case. Otherwise, use same port.
L218            if (ecb_is_roce) o_dev_udp_port[1*8+:8]  <= i_axis_tdata;
L219            else             o_host_udp_port[1*8+:8] <= i_axis_tdata;
L220          end
L221          'd35: begin
L222            if (ecb_is_roce) o_dev_udp_port[0*8+:8]  <= i_axis_tdata;
L223            else             o_host_udp_port[0*8+:8] <= i_axis_tdata;
L224          end
L225          'd36: begin
L226            if (ecb_is_roce) o_host_udp_port[1*8+:8] <= i_axis_tdata;
L227            else             o_dev_udp_port[1*8+:8]  <= i_axis_tdata;
L228          end
L229          'd37: begin
L230            if (ecb_is_roce) o_host_udp_port[0*8+:8] <= i_axis_tdata;
L231            else             o_dev_udp_port[0*8+:8]  <= i_axis_tdata;
L232          end
L233          'd38: udp_len[1*8+:8] <= i_axis_tdata;
L234          'd39: udp_len[0*8+:8] <= i_axis_tdata;
L235          'd42: begin
L236            ecb_cmd                       <= i_axis_tdata;
L237            roce_opcode                   <= i_axis_tdata;
L238          end
L239          'd43: ecb_flags                 <= i_axis_tdata;
L240          'd44: ecb_seq    [8+:8]         <= i_axis_tdata;
L241          'd45: ecb_seq    [0+:8]         <= i_axis_tdata;
L242          'd54: ecb_cmd                   <= i_axis_tdata;
L243          'd55: ecb_flags                 <= i_axis_tdata;
L244          'd56: ecb_seq        [8+:8]     <= i_axis_tdata;
L245          'd57: ecb_seq        [0+:8]     <= i_axis_tdata;
L246        endcase
L247      end
L248    end
L249  end

L251  always_ff @(posedge i_pclk) begin
L252    if (i_prst) begin
L253      cmd_addr <= '0;
L254      cmd_dout <= '0;
L255    end
L256    else begin
L257      if (decode_state == DCD_DATA) begin
L258        case(data_cnt)
L259          'd00: cmd_addr   [3*8+:8]  <= i_axis_tdata;
L260          'd01: cmd_addr   [2*8+:8]  <= i_axis_tdata;
L261          'd02: cmd_addr   [1*8+:8]  <= i_axis_tdata;
L262          'd03: cmd_addr   [0*8+:8]  <= i_axis_tdata;
L263          'd04: cmd_dout   [3*8+:8]  <= i_axis_tdata;
L264          'd05: cmd_dout   [2*8+:8]  <= i_axis_tdata;
L265          'd06: cmd_dout   [1*8+:8]  <= i_axis_tdata;
L266          'd07: cmd_dout   [0*8+:8]  <= i_axis_tdata;
L267        endcase
L268      end
L269      else if ((decode_state == DCD_IDLE) || (decode_state == DCD_FLUSH)) begin
L270        cmd_addr <= '0;
L271        cmd_dout <= '0;
L272      end
L273    end
L274  end

L277  always_ff @(posedge i_pclk) begin
L278    if (i_prst) begin
L279      decode_state                                          <= DCD_IDLE;
L280      tready                                                <= '0;
L281      decode_done                                           <= '0;
L282      decode_start                                          <= '0;
L283      decode_last                                           <= '0;
L284      decode_tlast_seen                                     <= '0;
L285      response_sent                                         <= '0;
L286      num_pairs                                             <= '0;
L287      ecb_is_roce                                           <= '0;
L288      byte_cnt                                              <= '0;
L289      data_cnt                                              <= '0;
L290      r_ecb_error                                           <= '0;
L291      ecb_seq_chk_error_latched                             <= '0;
L292      apb_send_cmd                                          <= '0;
L293      resp_trigger                                          <= '0;
L294      apb_axis_tvalid                                       <= '0;
L295      apb_axis_tlast                                        <= '0;
L296      apb_cnt                                               <= '0;
L297    end
L298    else begin
L299  
L300      apb_axis_tlast        <= '0;
L301      case (decode_state)
L302        DCD_IDLE        : begin
L303          decode_state              <= (i_axis_tvalid[0] || i_axis_tvalid[1])  ? DCD_HDR   : DCD_IDLE;
L304          tready                    <= (i_axis_tvalid[0] || i_axis_tvalid[1]);
L305          byte_cnt                  <= '0;
L306          data_cnt                  <= '0;
L307          decode_done               <= '0;
L308          response_sent             <= '0;
L309          r_ecb_error               <= '0;
L310          ecb_seq_chk_error_latched <= '0;
L311          resp_trigger              <= '0;
L312          apb_cnt                   <= '0;
L313        end
L314        DCD_HDR    : begin
L315          ecb_is_roce           <= i_axis_tvalid[1];
L316          decode_start          <= '0;
L317          decode_last           <= '0;
L318          decode_tlast_seen     <= hdr_tlast;
L319          byte_cnt              <= byte_cnt + 1'b1;
L320          decode_state          <= hdr_tlast ? DCD_DONE :
L321                                   (byte_cnt == (ecb_is_roce ? 'd59 : 'd47)) ? DCD_CHK_HDR : DCD_HDR;
L322          num_pairs             <= '0;
L323          tready                <= hdr_tlast ? '0 :
L324                                   !(byte_cnt == (ecb_is_roce ? 'd59 : 'd47));
L325          r_ecb_error           <= '0;
L326          resp_trigger          <= '0;
L327          apb_axis_tvalid       <= '0;
L328        end
L329        DCD_CHK_HDR: begin
L330          //If there is no sequence check error or other ecb errors, latch the current sequence number.
L331          //In case of an error, latched value stays the same.
L332          if (!ecb_error) begin
L333            seq_num_latch                                   <= ecb_seq;
L334            prev_seq_num_latch                              <= seq_num_latch;
L335            decode_state    <= DCD_DATA;
L336            tready          <= '1;
L337            apb_axis_tvalid <= '1;
L338          end
L339          else begin
L340            decode_state    <= DCD_FLUSH;
L341            tready          <= '1;
L342            resp_trigger    <= '1;
L343            apb_axis_tvalid <= '1;
L344          end
L345          ecb_seq_chk_error_latched                         <= ecb_seq_chk_error;
L346          r_ecb_error                                       <= ecb_error;
L347        end
L348        DCD_DATA      : begin
L349          data_cnt          <= data_cnt + 1;
L350          decode_state      <= (data_cnt == 'd7) ? DCD_WAIT : (i_axis_tlast) ? DCD_WAIT : DCD_DATA;
L351          tready            <= !(data_cnt == 'd7);
L352          decode_last       <= (i_axis_tlast) || ((num_pairs == total_pairs) && (ecb_is_roce)) ? 1 : decode_last;
L353          decode_tlast_seen <= (i_axis_tlast) ? 1 : decode_tlast_seen;
L354          num_pairs         <= (data_cnt == 'd7) ? num_pairs + 1 : num_pairs;
L355          apb_cnt           <= apb_cnt + (data_cnt <= 'd3);
L356          apb_axis_tvalid   <= (data_cnt <= 'd2);
L357        end
L358        DCD_WAIT: begin
L359          if (apb_cmd_done_sync) begin
L360            apb_send_cmd  <= '0;
L361            decode_state  <= DCD_WAIT_STATUS;
L362          end
L363          else begin
L364            decode_state <= DCD_WAIT;
L365            apb_send_cmd  <= '1;
L366          end
L367          data_cnt        <= '0;
L368        end
L369        DCD_WAIT_STATUS: begin
L370          if (cmd_err_sync) begin
L371            decode_state    <= DCD_FLUSH;
L372            tready          <= !decode_tlast_seen;
L373            resp_trigger    <= '1;
L374            apb_axis_tvalid <= '1;
L375          end
L376          else if (!decode_last && (ecb_block) && !r_ecb_error) begin
L377            decode_state    <= DCD_LATCH_WRITE;
L378            tready          <= '0;
L379            apb_axis_tvalid <= '1;
L380          end
L381          else begin
L382            decode_state    <= DCD_FLUSH;
L383            tready          <= !decode_tlast_seen;
L384            resp_trigger    <= '1;
L385            apb_axis_tvalid <= '1;
L386          end
L387          if (cmd_err_sync && !r_ecb_error) begin
L388            seq_num_latch                                 <= prev_seq_num_latch;
L389          end
L390          data_cnt        <= '0;
L391        end
L392        DCD_LATCH_WRITE: begin
L393          if (!apb_cmd_done_sync && (apb_cnt == 'd7)) begin
L394            decode_state    <= DCD_DATA;
L395            tready          <= '1;
L396            apb_axis_tvalid <= '1;
L397            apb_cnt         <= '0;
L398          end
L399          else begin
L400            apb_cnt           <= apb_cnt + (apb_cnt < 'd7);
L401            apb_axis_tvalid   <= (apb_cnt < 'd7);
L402          end
L403        end
L404        DCD_FLUSH: begin
L405          decode_state      <= (response_sent && decode_tlast_seen) ? DCD_DONE : DCD_FLUSH;
L406          tready            <= (i_axis_tlast) ? '0 : tready;
L407          decode_last       <= (i_axis_tlast) || ((num_pairs == total_pairs) && (ecb_is_roce)) ? 1 : decode_last;
L408          decode_tlast_seen <= (i_axis_tlast) ? 1 : decode_tlast_seen;
L409          response_sent     <= (o_axis_tlast && ((i_axis_tready && o_axis_tvalid) || (drop_packet))) ? '1 : response_sent;
L410          apb_axis_tvalid   <= (apb_cnt < 'd7);
L411          apb_cnt           <= apb_cnt + (apb_cnt < 'd7);
L412          apb_axis_tlast    <= (apb_cnt == 'd6) && apb_axis_tvalid;
L413        end
L414        DCD_DONE:  begin
L415          decode_state <= DCD_IDLE;
L416          decode_done  <= '1;
L417          tready       <= '0;
L418        end
L419        default : begin
L420          decode_state   <= DCD_IDLE;
L421        end
L422      endcase
L423    end
L424  end
```

（只列前 300 行，其餘見原始檔。）

行號連結：[L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L68-L68)、[L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L93-L93)、[L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L94-L94)、[L95](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L95-L95)、[L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L96-L96)、[L132](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L132-L132)、[L133](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L133-L133)、[L134](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L134-L134)、[L183](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L183-L183)、[L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L184-L184)、[L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L185-L185)、[L188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L188-L249)、[L251](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L251-L274)、[L277](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L277-L424)

</details>
