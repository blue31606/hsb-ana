# `rx_parser`：欄位抽取・分類・IPv4 checksum

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › **欄位抽取・分類・IPv4 checksum**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形），is_stx・is_ls・is_ptp・is_btx。回到模組頁：[`rx_parser`](README.md)。

## 概要

從封包開頭（`axis_to_vec` 取前 58 byte）抽出 Ethernet、VLAN、IPv4、UDP、BTH 欄位，計算 IPv4 header checksum，把封包分類成 `is_stx`（感測器 TX）、`is_ls`（控制）、`is_ptp`、`is_btx`（bridge）等旗標，寫進 metadata FIFO。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_dev_ip_addr`、`i_dev_mac_addr` |
| → | `u_roce_ack` | `is_stx`、`r_is_vlan`、`r_vlan_tci` |
| → | `hdr_buffer` | `hdr_din`、`proc_pipeline` |
| → | `ipv4_buffer` | `parser_ipv4_chksum_iserr`、`proc_pipeline` |
| → | `其他（輸出埠）` | `o_ptp_sync_msg` |

### 原始碼

**宣告**

```systemverilog
L156  logic                                 parser_ipv4_chksum_iserr;
L205  logic                       r_is_vlan;
L206  logic [15:0]                r_vlan_tci;
L282  logic [IPV4_STAGES-1:0]    proc_pipeline;
L474  logic is_stx;
L489  logic [AXI_HDR_WIDTH-1:0] hdr_din;
```

**用到上面訊號的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)）

```systemverilog
L287  always_ff @(posedge host_clk) begin
L288    if (host_rst) begin
L289      proc_pipeline               <= '0;
L290      axis_rx_tlast_prev          <= '0;
L291      one_cycle                   <= '0;
L292    end
L293    else begin
L294      proc_pipeline[IPV4_STAGES-1:1] <= {proc_pipeline[IPV4_STAGES-2:0]};
L295      proc_pipeline[0]               <= (proc_pipeline[0] && !one_cycle) ? '0 : hdr_valid;  // Pulse hdr_valid
L296      axis_rx_tlast_prev             <= i_axis_rx_tlast && i_axis_rx_tvalid;
L297      // Back to back single-cycle packets
L298      one_cycle                      <= (HDR_DECODE_BEAT != 0) ? '0 : (i_axis_rx_tvalid && axis_rx_tlast_prev);
L299    end
L300  end

L325  always_ff @(posedge host_clk) begin
L326    if (host_rst) begin
L327      ipv4_calc_stage1                    <= '{default:0};
L328      ipv4_calc_stage2                    <= '{default:0};
L329      ipv4_calc_stage3                    <= '{default:0};
L330      ipv4_calc_stage4                    <= '{default:0};
L331      parser_ipv4_chksum_err_cnt          <= '0;
L332      parser_ipv4_chksum_iserr            <= '0;
L333      is_ipv4_type                        <= '0;
L334      ack_pkt_done                        <= '0;
L335      ack_pkt_is_err                      <= '0;
L336    end
L337    else begin
L338      is_ipv4_type <= {is_ipv4_type[IPV4_STAGES-3:0],(eth_hdr_i.ethertype == 16'h0800)};
L339      ack_pkt_done   <= i_axis_rx_tvalid && i_axis_rx_tlast;
L340      ack_pkt_is_err <= fcs_err_data || buf_rls_afull;
L341      //If the packet is IPv4 and there is a IPv4 checksum failure, add to stat counter. Reset on sync'ed SW signal.
L342      if (inst_dec_stat_rst) begin
L343        parser_ipv4_chksum_err_cnt          <= '0;
L344      end
L345      else begin
L346        parser_ipv4_chksum_err_cnt          <= (parser_ipv4_chksum_err_cnt[32]) ? '1 : parser_ipv4_chksum_err_cnt + parser_ipv4_chksum_iserr;
L347      end
L348  
L349      if (hdr_valid) begin
L350        ipv4_calc_stage1[0]               <= {ip_hdr_i.ver_ihl, ip_hdr_i.dscp_ecn} + ip_hdr_i.length;
L351        ipv4_calc_stage1[1]               <= ip_hdr_i.id + ip_hdr_i.flags_frag;
L352        ipv4_calc_stage1[2]               <= {ip_hdr_i.ttl, ip_hdr_i.protocol} + ip_hdr_i.chksum;
L353        ipv4_calc_stage1[3]               <= ip_hdr_i.src_addr[31:16] + ip_hdr_i.src_addr[15:0];
L354        ipv4_calc_stage1[4]               <= ip_hdr_i.dest_addr[31:16] + ip_hdr_i.dest_addr[15:0];
L355      end
L356  
L357      if (proc_pipeline[0]) begin
L358        ipv4_calc_stage2[0]               <= ipv4_calc_stage1[0][15:0] + ipv4_calc_stage1[1][15:0];
L359        ipv4_calc_stage2[1]               <= ipv4_calc_stage1[2][15:0] + ipv4_calc_stage1[3][15:0];
L360        ipv4_calc_stage2[2]               <= ipv4_calc_stage1[4][15:0] + (ipv4_calc_stage1[0][16] + ipv4_calc_stage1[1][16] + ipv4_calc_stage1[2][16] + ipv4_calc_stage1[3][16] + ipv4_calc_stage1[4][16]);
L361      end
L362  
L363      if (proc_pipeline[1]) begin
L364        ipv4_calc_stage3[0]               <= ipv4_calc_stage2[0][15:0] + ipv4_calc_stage2[1][15:0];
L365        ipv4_calc_stage3[1]               <= ipv4_calc_stage2[2][15:0] + (ipv4_calc_stage2[0][16] + ipv4_calc_stage2[1][16] + ipv4_calc_stage2[2][16]);
L366      end
L367  
L368      if (proc_pipeline[2]) begin
L369        ipv4_calc_stage4[0]               <= (ipv4_calc_stage3[0][16] + ipv4_calc_stage3[1][16]) + ipv4_calc_stage3[0][15:0] + ipv4_calc_stage3[1][15:0];
L370      end
L371  
L372      if (proc_pipeline[3] && (is_ipv4_type[3])) begin
L373        parser_ipv4_chksum_iserr        <= !(&(ipv4_calc_stage4[0][15:0] + ipv4_calc_stage4[0][16]));
L374      end
L375      else begin
L376        parser_ipv4_chksum_iserr        <= '0;
L377      end
L378    end
L379  end

L493  always_ff @(posedge host_clk) begin
L494    if (host_rst) begin
L495      eth_mac_dest_match_lsb      <= '0;
L496      eth_mac_dest_match_msb      <= '0;
L497      eth_mac_dest_bcast          <= '0;
L498      eth_mac_ptp_match           <= '0;
L499      eth_type_arp                <= '0;
L500      eth_type_ptp                <= '0;
L501      rx_msg_type_ptp_hdr         <= '0;
L502      ip_dest_addr_match_lsb      <= '0;
L503      ip_dest_addr_match_msb      <= '0;
L504      prot_is_udp                 <= '0;
L505      prot_is_ping                <= '0;
L506      ecb_port_match              <= '0;
L507      stx_port_match              <= '0;
L508      roce_ecb_dest_qp_match      <= '0;
L509      bootp_port_match            <= '0;
L510      loopback_port_match         <= '0;
L511      arp_tpa_match               <= '0;
L512      hdr_din_mac                 <= '0;
L513      bth_dest_qp                 <= '0;
L514      bth_tx_opcode_match         <= '0;
L515      stx_not_empty               <= '0;
L516      r_is_vlan                   <= '0;
L517      r_vlan_tci                  <= '0;
L518    end
L519    else begin
L520      if (hdr_valid) begin
L521        eth_mac_dest_match_lsb <= eth_hdr_i.dest_mac[23:0] == i_dev_mac_addr[23:0];
L522        eth_mac_dest_match_msb <= eth_hdr_i.dest_mac[47:24] == i_dev_mac_addr[47:24];
L523        eth_mac_dest_bcast     <= &eth_hdr_i.dest_mac;
L524        eth_type_arp           <= (eth_hdr_i.ethertype == 16'h0806);
L525        eth_mac_ptp_match      <= (eth_hdr_i.dest_mac == PTP_FW_MULTI_ADDR) || (eth_hdr_i.dest_mac == PTP_NON_FW_MULTI_ADDR) ;
L526        ip_dest_addr_match_lsb <= ip_hdr_i.dest_addr[15:0] == i_dev_ip_addr[15:0];
L527        ip_dest_addr_match_msb <= ip_hdr_i.dest_addr[31:16] == i_dev_ip_addr[31:16];
L528        prot_is_udp            <= (ip_hdr_i.protocol == UDP);
L529        prot_is_ping           <= (ip_hdr_i.protocol == ICMP) && (ping_hdr_i.icmp_type == 8'h8);
L530        ecb_port_match         <= (udp_hdr_i.dest_port == cfg_ecb_udp_port);
L531        stx_port_match         <= udp_hdr_i.dest_port == cfg_stx_udp_port;
L532        bootp_port_match       <= (udp_hdr_i.dest_port == BOOTP_UDP_PORT);
L533        loopback_port_match    <= (udp_hdr_i.dest_port == LOOPBCK_UDP_PORT);
L534        roce_ecb_dest_qp_match <= (bth_hdr_i.dest_qp == cfg_roce_ecb_dest_qp);
L535        eth_type_ptp           <= (eth_hdr_i.ethertype == 16'h88F7);
L536        rx_msg_type_ptp_hdr    <= hdr_array[14][3:0];
L537        arp_tpa_match          <= (arp_hdr_i.tpa == i_dev_ip_addr);
L538        hdr_din_mac            <= {eth_hdr_i.dest_mac[7:0], eth_hdr_i.dest_mac[15:8], eth_hdr_i.dest_mac[23:16],
L539                                 eth_hdr_i.dest_mac[31:24], eth_hdr_i.dest_mac[39:32], eth_hdr_i.dest_mac[47:40]};
L540        bth_dest_qp            <= bth_hdr_i.dest_qp;
L541        bth_tx_opcode_match    <= (opcode_is_uc && opcode_is_send) || (opcode_is_rc && (opcode_is_write || opcode_is_send) && ENABLE_ROCE_ACK);
L542        stx_not_empty          <= udp_hdr_i.length > 'd16; // Is not empty packet
L543        r_is_vlan              <= is_vlan;
L544        r_vlan_tci             <= vlan_tci;
L545      end
L546    end
L547  end
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L287](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L287-L300)、[L325](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L325-L379)、[L493](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L493-L547)

</details>
