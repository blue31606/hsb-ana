# `bridge_pkt_proc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`bridge_pkt_proc`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](bridge_pkt_proc-logic.svg)](bridge_pkt_proc-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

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

## 宣告

```systemverilog
L108  logic [31:0] stat_reg [bridge_nstat];
L158  logic   [  NUM_HOST-1:0]  dest_empty;
L161  logic   [  NUM_HOST-1:0]  dest_val_reg;
L170  logic [W_SENSOR_IDX-1:0]        sif_gnt_idx;
L365  logic   [           1:0] hif_mux_axis_tuser [NUM_HOST];
L387  logic [  NUM_HOST-1:0]  hif_gnt;
L388  logic [NUM_SENSOR-1:0]  sif_gnt;
L389  logic [NUM_SENSOR-1:0]  r_sif_gnt [IS_PTP_DEL:0];
L624  logic [NUM_SENSOR-1:0] del_req_val;
L625  logic                  del_req_dval;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv)）：

```systemverilog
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

L283      assign dest_buf_rd[i] = (!dest_buf_rd_active[i] && !dest_empty[i]);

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

L428  always_comb begin
L429    gnt_idx = sif_gnt_idx;
L430    for (int i = 0; i < NUM_HOST; i++) begin
L431      if (hif_gnt[i]) begin
L432        gnt_idx = i+NUM_SENSOR;
L433      end
L434    end
L435  end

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

L489  assign is_gnt = (hif_gnt || sif_gnt);

L572      assign hif_mux_axis_tuser [i] = '0;

L605      assign o_hif_axis_tuser[i] = 'd0;

L726      always_ff @(posedge i_pclk) begin
L727        if (i_prst) begin
L728          sif_res_time[i]       <= '0;
L729          sif_res_latch[i]      <= '1;
L730          sif_correction_val[i] <= '0;
L731        end
L732        else begin
L733          sif_res_time[i] <= i_chk_del_req[i] && !i_is_del_req[i] ? '0                    :
L734                              is_ptp[i] && sif_res_latch[i]        ? '0                    : // Reset timer
L735                              sif_res_latch[i]                     ? sif_res_time[i]       : // Stop timer
L736                                                                    sif_res_time[i] + 1'b1;
L737  
L738          sif_res_latch[i] <= i_chk_del_req[i] && !i_is_del_req[i] ? 1'b1         :
L739                              del_req_val [i] && del_req_dval      ? 1'b1         : // Stop Timer
L740                              is_ptp[i]                            ? 1'b0         : // Start Timer
L741                                                                  sif_res_latch[i];
L742          sif_correction_val[i] <= sif_res_time[i] * default_inc; // Value is 1 cycle delayed
L743        end
L744      end
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L110-L110)、[L228](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L228-L262)、[L266](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L266-L281)、[L283](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L283-L283)、[L288](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L288-L288)、[L289](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L289-L289)、[L292](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L292-L307)、[L428](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L428-L435)、[L469](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L469-L486)、[L489](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L489-L489)、[L572](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L572-L572)、[L605](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L605-L605)、[L726](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L726-L744)
