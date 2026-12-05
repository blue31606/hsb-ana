# `roce_ack`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › [`roce_ack`](roce_ack.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](roce_ack-logic.svg)](roce_ack-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_host_qp_ram` | `host_qp_rd_valid` |
| ← | `其他（輸入埠）` | `i_eth_hdr`、`i_ip_hdr`、`i_is_stx`、`i_pkt_done`、`i_pkt_is_err`、`i_stx_ready`、`i_udp_hdr` |
| ← | `i_vlan_*（輸入埠）` | `i_vlan_tuser` |
| ← | `roce_ack_to_axis` | `resp_busy` |
| → | `err_fifo` | `pkt_err`、`pkt_err_wr` |
| → | `roce_ack_to_axis` | `vlan_tuser_r` |

## 宣告

```systemverilog
L104  logic [W_USER-1:0] vlan_tuser_r;
L195  logic pkt_err;
L196  logic pkt_err_wr;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv)）：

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
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L107](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L107-L124)、[L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L219-L253)、[L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L256-L358)
