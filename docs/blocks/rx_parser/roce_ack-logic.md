# `roce_ack`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › [`roce_ack`](roce_ack.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`roce_ack`](roce_ack.md)。

## 概要

RoCE RC（可靠連線）接收端的 ACK / NAK 產生。每個封包的 header（Ethernet / IP / UDP / BTH）在 `i_hdr_valid` 時鎖存；`pending_*` 記住這個封包的資訊（是不是 STX 資料、是否為訊息的第一 / 最後封包、屬於哪個 sensor 通道），等封包收完（`i_pkt_done`，並帶有是否出錯）再決定回應。決策（依優先順序）：(1) 該通道尚未初始化——採用這個封包的 PSN 作為起點並 ACK；(2) 錯誤注入（測試用）——回 NAK 或 RNR NAK；(3) 啟用 RNR 且下游 STX 通道未就緒——回 RNR NAK（請對方稍後重送）；(4) PSN 等於期望值——接受，期望 PSN 加一、訊息結束時 MSN 加一，若封包要求 ACK（`ack_req`）就回 ACK；(5) PSN 大於期望值（中間掉包）——丟棄並回 NAK（sequence error，同一段只回一次，`has_nacked`）；(6) PSN 小於期望值（重複）——丟棄、不回應。新的 PSN / MSN 寫回每通道的狀態 RAM（`sts_ram_*`），回應封包由 `roce_ack_to_axis` 產生，丟棄判定（`pkt_err`）寫進 `err_fifo` 給資料路徑丟包。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_host_qp_ram` | `host_qp_rd_valid` |
| ← | `其他（輸入埠）` | `i_eth_hdr`、`i_ip_hdr`、`i_is_stx`、`i_pkt_done`、`i_pkt_is_err`、`i_stx_ready`、`i_udp_hdr` |
| ← | `i_vlan_*（輸入埠）` | `i_vlan_tuser` |
| ← | `roce_ack_to_axis` | `resp_busy` |
| → | `err_fifo` | `pkt_err`、`pkt_err_wr` |
| → | `roce_ack_to_axis` | `vlan_tuser_r` |

### 原始碼

**宣告**

```systemverilog
L104  logic [W_USER-1:0] vlan_tuser_r;
L131  logic ack_enable;
L132  logic inj_err_en;
L133  logic inj_err_rnr_en;
L134  logic psn_check_enable;
L135  logic ack_first;
L136  logic enable_rnr;
L151  logic [PSN_RAM_SIZE-1:0] sts_ram_data;
L152  logic [W_RAM_ADDR-1:0]   sts_ram_addr;
L153  logic [W_RAM_ADDR-1:0]   sts_ram_wraddr;
L154  logic [PSN_RAM_SIZE-1:0] sts_ram_wrdata;
L155  logic                    sts_ram_wren;
L156  logic                    sts_ram_rden;
L182  logic [23:0] psn_exp;
L183  logic [23:0] msn;
L184  logic [23:0] psn_next;
L185  logic [23:0] msn_next;
L187  logic [W_QP-1:0] sif_idx;
L189  logic resp_trigger;
L190  logic ack;
L191  logic rnr_nak;
L193  logic is_last_pkt;
L194  logic is_first_pkt;
L195  logic pkt_err;
L196  logic pkt_err_wr;
L197  logic inj_err;
L198  logic is_rc;
L199  logic ack_req;
L200  logic has_nacked;
L201  logic is_nacked;
L202  logic has_inited;
L205  logic              pending_valid;
L206  logic              pending_is_first;
L207  logic              pending_is_last;
L208  logic [W_QP-1:0]   pending_sif_idx;
L209  logic              pending_is_stx;
L210  logic              pending_is_stx_skid;
L211  logic              pending_is_stx_skid_valid;
L212  logic              pkt_done_d1;
L213  logic              pkt_is_err_d1;
L214  logic              pkt_done_valid;
L215  logic              pkt_done_is_err;
L383  logic [7:0] err_cnt;
L409  logic is_err;
L438  logic resp_valid;
L440  logic [RESP_BYTES*8-1:0] resp_data;
L441  logic [RESP_BYTES*8-1:0] resp_data_be;
L443  logic resp_busy;
L445  logic              resp_tvalid;
L446  logic              resp_tlast;
L447  logic [W_USER-1:0] resp_tuser;
L448  logic [W_KEEP-1:0] resp_tkeep;
L449  logic [W_DATA-1:0] resp_tdata;
L450  logic              resp_tready;
L477  logic [15:0] udp_len;
L478  logic [7:0]  rsp_opcode;
L479  logic [7:0]  ack_syndrome;
L480  logic [4:0]  rnr_timer;
L481  logic [23:0] host_qp;
L483  logic [15:0] ipv4_chksum;
L484  logic [15:0] ipv4_len;
L524  logic [16:0]                          ipv4_calc_stage1;
L525  logic [16:0]                          ipv4_calc_stage2;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv)）

```systemverilog
L107  always_ff @(posedge i_pclk) begin
L108    if (i_prst) begin
L109      eth_hdr_r <= '{default:0};
L110      ip_hdr_r  <= '{default:0};
L111      udp_hdr_r <= '{default:0};
L112      bth_hdr_r <= '{default:0};
L113      vlan_tuser_r <= '0;
L114    end
L115    else begin
L116      if (i_hdr_valid) begin
L117        eth_hdr_r <= i_eth_hdr;
L118        ip_hdr_r  <= i_ip_hdr;
L119        udp_hdr_r <= i_udp_hdr;
L120        bth_hdr_r <= i_bth_hdr;
L121        vlan_tuser_r <= i_vlan_tuser;
L122      end
L123    end
L124  end

L138  assign ack_enable        = i_ctrl_reg[0];

L139  assign inj_err_en        = i_ctrl_reg[1];

L140  assign psn_check_enable  = i_ctrl_reg[2];

L141  assign ack_first         = i_ctrl_reg[3];

L142  assign inj_err_rnr_en    = i_ctrl_reg[4];

L143  assign enable_rnr        = i_ctrl_reg[5];

L160  always @ (posedge i_pclk) begin
L161    if (i_prst) begin
L162      sts_ram      <= '{default:'0};
L163      sts_ram_data <= '0;
L164    end
L165    else begin
L166      if (sts_ram_wren) begin
L167        sts_ram[sts_ram_addr] <= sts_ram_wrdata;
L168      end
L169      if (sts_ram_rden) begin
L170        sts_ram_data     <= sts_ram[sts_ram_addr];
L171      end
L172    end
L173  end

L219  always_ff @(posedge i_pclk) begin
L220    if (i_prst) begin
L221      pending_valid    <= '0;
L222      pending_is_first <= '0;
L223      pending_is_last  <= '0;
L224      pending_sif_idx  <= '0;
L225      pending_is_stx_skid       <= '0;
L226      pending_is_stx_skid_valid <= '0;
L227      pkt_done_d1      <= '0;
L228      pkt_is_err_d1    <= '0;
L229    end
L230    else begin
L231      pkt_done_d1   <= i_pkt_done;
L232      pkt_is_err_d1 <= i_pkt_is_err;
L233  
L234      if (pending_valid && !pkt_done_valid) begin
L235        pending_valid    <= pending_valid;
L236        pending_is_first <= pending_is_first;
L237        pending_is_last  <= pending_is_last;
L238        pending_sif_idx  <= pending_sif_idx;
L239        if (!pending_is_stx_skid_valid) begin
L240          pending_is_stx_skid       <= i_is_stx && (i_bth_hdr.opcode[7:4] == BTH_RC);
L241          pending_is_stx_skid_valid <= '1;
L242        end
L243      end
L244      else begin
L245        pending_valid    <= i_hdr_valid;
L246        pending_is_first <= is_first_pkt;
L247        pending_is_last  <= is_last_pkt;
L248        pending_sif_idx  <= sif_idx;
L249        pending_is_stx_skid       <= '0;
L250        pending_is_stx_skid_valid <= '0;
L251      end
L252    end
L253  end

L256  always @(posedge i_pclk) begin
L257    if (i_prst) begin
L258      msn_next     <= '0;
L259      psn_next     <= '0;
L260      sts_ram_wraddr <= '0;
L261      resp_trigger <= '0;
L262      ack          <= '0;
L263      rnr_nak      <= '0;
L264      pkt_err      <= '0;
L265      sts_ram_wren <= '0;
L266      pkt_err_wr   <= '0;
L267    end
L268    else begin
L269      if (pending_valid) begin
L270        if (!pending_is_stx) begin
L271          msn_next     <= msn;
L272          psn_next     <= psn_exp;
L273          resp_trigger <= '0;
L274          ack          <= '0;
L275          rnr_nak      <= '0;
L276          pkt_err      <= '0;
L277          sts_ram_wren <= '0;
L278          pkt_err_wr   <= pkt_done_valid;
L279        end
L280        else if (!has_inited) begin // Initialize the PSN RAM
L281          msn_next       <= pending_is_last;
L282          psn_next       <= bth_hdr_r.psn + 1;
L283          sts_ram_wraddr <= pending_sif_idx[W_RAM_ADDR-1:0];
L284          resp_trigger   <= pkt_done_valid && !pkt_done_is_err && ack_req;
L285          ack            <= '1;
L286          rnr_nak        <= '0;
L287          pkt_err        <= '0;
L288          sts_ram_wren   <= pkt_done_valid && !pkt_done_is_err;
L289          pkt_err_wr     <= pkt_done_valid;
L290        end
L291        else if (inj_err) begin // Error Injection
L292          msn_next       <= msn;
L293          psn_next       <= psn_exp;
L294          sts_ram_wraddr <= pending_sif_idx[W_RAM_ADDR-1:0];
L295          resp_trigger   <= pkt_done_valid && !pkt_done_is_err && !has_nacked;
L296          ack            <= '0;
L297          rnr_nak        <= inj_err_rnr_en;
L298          pkt_err        <= '1;
L299          sts_ram_wren   <= pkt_done_valid && !pkt_done_is_err;
L300          pkt_err_wr     <= pkt_done_valid;
L301        end
L302        else if (!i_stx_ready[pending_sif_idx] && enable_rnr) begin
L303          msn_next       <= msn;
L304          psn_next       <= psn_exp;
L305          sts_ram_wraddr <= pending_sif_idx[W_RAM_ADDR-1:0];
L306          resp_trigger   <= pkt_done_valid && !pkt_done_is_err && !has_nacked;
L307          ack            <= '0;
L308          rnr_nak        <= '1;
L309          pkt_err        <= '1;
L310          sts_ram_wren   <= pkt_done_valid && !pkt_done_is_err;
L311          pkt_err_wr     <= pkt_done_valid;
L312        end
L313        else if (bth_hdr_r.psn == psn_exp) begin // Ack the packet if is next in sequence
L314          msn_next       <= msn + pending_is_last;
L315          psn_next       <= psn_exp + 1;
L316          sts_ram_wraddr <= pending_sif_idx[W_RAM_ADDR-1:0];
L317          resp_trigger   <= pkt_done_valid && !pkt_done_is_err && ack_req;
L318          ack            <= '1;
L319          rnr_nak        <= '0;
L320          pkt_err        <= '0;
L321          sts_ram_wren   <= pkt_done_valid && !pkt_done_is_err;
L322          pkt_err_wr     <= pkt_done_valid;
L323        end
L324        else if (bth_hdr_r.psn > psn_exp) begin // Drop the packet if out of order
L325          msn_next       <= msn;
L326          psn_next       <= psn_exp;
L327          sts_ram_wraddr <= pending_sif_idx[W_RAM_ADDR-1:0];
L328          resp_trigger   <= pkt_done_valid && !pkt_done_is_err && !has_nacked;
L329          ack            <= '0;
L330          rnr_nak        <= '0;
L331          pkt_err        <= '1;
L332          sts_ram_wren   <= pkt_done_valid && !pkt_done_is_err;
L333          pkt_err_wr     <= pkt_done_valid;
L334        end
L335        else begin  // Drop the packet if duplicate
L336          msn_next       <= msn;
L337          psn_next       <= psn_exp;
L338          sts_ram_wraddr <= pending_sif_idx[W_RAM_ADDR-1:0];
L339          resp_trigger   <= '0;
L340          ack            <= '0;
L341          rnr_nak        <= '0;
L342          pkt_err        <= '1;
L343          sts_ram_wren   <= pkt_done_valid && !pkt_done_is_err;
L344          pkt_err_wr     <= pkt_done_valid;
L345        end
L346      end
L347      else begin
L348        sts_ram_wren <= '0;
L349        pkt_err_wr   <= '0;
L350        msn_next     <= msn;
L351        psn_next     <= psn_exp;
L352        resp_trigger <= '0;
L353        ack          <= '0;
L354        rnr_nak      <= '0;
L355        pkt_err      <= '0;
L356      end
L357    end
L358  end

L360  assign sif_idx        = (i_bth_hdr.dest_qp[7:1] - 1);

L361  assign sts_ram_addr   = sts_ram_wren ? sts_ram_wraddr : sif_idx[W_RAM_ADDR-1:0];

L362  assign sts_ram_rden   = i_hdr_valid;

L363  assign sts_ram_wrdata = {'1, is_nacked, msn_next, psn_next};

L364  assign pending_is_stx = pending_is_stx_skid_valid ? pending_is_stx_skid : (i_is_stx && (i_bth_hdr.opcode[7:4] == BTH_RC));

L365  assign pkt_done_valid = pkt_done_d1 || i_pkt_done;

L366  assign pkt_done_is_err = pkt_done_d1 ? pkt_is_err_d1 : i_pkt_is_err;

L368  assign ack_req = (bth_hdr_r.a_rsv7[7]);

L369  assign psn_exp = sts_ram_data[23:0];

L371  assign is_last_pkt  = (i_bth_hdr.opcode[3:0] inside {BTH_SEND_LAST, BTH_SEND_ONLY, BTH_WRITE_LAST, BTH_WRITE_ONLY});

L372  assign is_first_pkt = (i_bth_hdr.opcode[3:0] inside {BTH_SEND_FIRST, BTH_SEND_ONLY, BTH_WRITE_FIRST, BTH_WRITE_ONLY});

L373  assign is_rc        = (bth_hdr_r.opcode[7:4] == BTH_RC);

L374  assign msn          = sts_ram_data[47:24];

L375  assign has_nacked   = sts_ram_data[48];

L376  assign is_nacked    = (ack) ? '0 : (resp_trigger && !ack) || has_nacked;

L377  assign has_inited   = sts_ram_data[49];

L386  always_ff @(posedge i_pclk) begin
L387    if (i_prst) begin
L388      inj_err <= '0;
L389      err_cnt <= '0;
L390    end
L391    else begin
L392      if (i_hdr_valid && i_is_stx && (i_bth_hdr.opcode[7:4] == BTH_RC) && inj_err_en) begin
L393        if (is_first_pkt) begin
L394          inj_err <= '0;
L395          err_cnt <= '0;
L396        end
L397        else begin
L398          inj_err <= (err_cnt == '1);
L399          err_cnt <= err_cnt + 1;
L400        end
L401      end
L402    end
L403  end

L432  assign o_is_err = is_err & psn_check_enable;

L471  assign resp_valid = resp_trigger & ack_enable;

L486  assign ipv4_len      = udp_len + 20;

L488  assign resp_data = {
L489    // Ethernet Header 14 Bytes
L490    eth_hdr_r.src_mac,eth_hdr_r.dest_mac,  // Swap src and dest mac addresses
L491    eth_hdr_r.ethertype,
L492    // IPv4 Header 20 Bytes
L493    ip_hdr_r.ver_ihl, ip_hdr_r.dscp_ecn, ipv4_len,
L494    ip_hdr_r.id, ip_hdr_r.flags_frag,
L495    ip_hdr_r.ttl, ip_hdr_r.protocol, ipv4_chksum,
L496    ip_hdr_r.dest_addr,// Swap src and dest addresses
L497    ip_hdr_r.src_addr,
L498    // UDP Header 8 bytes
L499    udp_hdr_r.src_port, udp_hdr_r.dest_port,  // Don't swap src and dest ports for 0x12b7 RoCE udp
L500    udp_len, 16'h0,
L501    // BTH Header 12 Bytes
L502    rsp_opcode,bth_hdr_r.s_m_pad_tver,bth_hdr_r.pkey,8'h0,host_qp,
L503    8'h0,psn_exp,
L504    // AETH Header 4 Bytes
L505    ack_syndrome, msn_next
L506  };

L508  assign udp_len           = BTH_BYTES + AETH_BYTES + ICRC_BYTES + UDP_BYTES;

L509  assign rsp_opcode        = 8'h11;

L510  assign ack_syndrome[7:5] = ack ? 3'h0 : rnr_nak ? 3'h1 : 3'h3; // ACK or NAK

L511  assign ack_syndrome[4:0] = ack ? '1 : (rnr_nak ? rnr_timer : 5'h00); // Credit Disable ACK, RNR timer, or NAK code 0x00

L516      assign resp_data_be[k*8+:8] = resp_data[(RESP_BYTES-1-k)*8+:8];

L527  always_ff @(posedge i_pclk) begin
L528    if (i_prst) begin
L529      ipv4_calc_stage1                 <= '0;
L530      ipv4_calc_stage2                 <= '0;
L531    end
L532    else begin
L533      ipv4_calc_stage1               <= {1'b0,ip_hdr_r.chksum[15:0]} + {1'b0,ip_hdr_r.length[15:0]} - {1'b0,ipv4_len[15:0]};
L534      ipv4_calc_stage2               <= ipv4_calc_stage1[15:0] + ipv4_calc_stage1[16];
L535    end
L536  end
```

（只列前 300 行，其餘見原始檔。）

行號連結：[L107](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L107-L124)、[L138](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L138-L138)、[L139](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L139-L139)、[L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L140-L140)、[L141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L141-L141)、[L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L142-L142)、[L143](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L143-L143)、[L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L160-L173)、[L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L219-L253)、[L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L256-L358)、[L360](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L360-L360)、[L361](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L361-L361)、[L362](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L362-L362)、[L363](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L363-L363)、[L364](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L364-L364)、[L365](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L365-L365)、[L366](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L366-L366)、[L368](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L368-L368)、[L369](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L369-L369)、[L371](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L371-L371)、[L372](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L372-L372)、[L373](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L373-L373)、[L374](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L374-L374)、[L375](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L375-L375)、[L376](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L376-L376)、[L377](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L377-L377)、[L386](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L386-L403)、[L432](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L432-L432)、[L471](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L471-L471)、[L486](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L486-L486)、[L488](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L488-L506)、[L508](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L508-L508)、[L509](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L509-L509)、[L510](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L510-L510)、[L511](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L511-L511)、[L516](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L516-L516)、[L527](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L527-L536)

</details>
