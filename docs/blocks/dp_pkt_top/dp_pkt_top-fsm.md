# `dp_pkt_top`：header FSM

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **header FSM**

一個 FSM 服務所有 VP 與 host 埠。IDLE 時 rrarb 選出 VP；LOAD_STS 到 CALC 逐拍讀這個 VP 的設定 word 並算出位址與 header 欄位；到 `fsm_cnt_target` 時做 commit 握手，同時啟動 `dp_pkt`（payload）與 `dp_pkt_hdr`（header）；STORE 回寫狀態 RAM；HDR_WAIT 等共用的 header 產生器空下來。中間封包只讀 7 個 word，而且 commit 可以等上一包快送完時才發生，所以 header 計算與上一包的傳送重疊（見 [performance §3](../system/performance.md#3-hsb-內部的封包間隔逐拍模型)）。紅色是 preempt：有 frame 結束待送時放棄資料封包的計算，讓 metadata 先送。

[![header FSM](dp_pkt_top-fsm.svg)](dp_pkt_top-fsm.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## header FSM（roce_state）

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_config_ram` | `cfg_ram_data`、`cfg_ram_rd_valid` |
| ← | `dp_data_inst` | `crc_idx`、`crc_out`、`crc_valid`、`hif_not_busy_soon`、`sif_tlast`、`unsync`、`unsync_cnt` |
| ← | `u_reg_map` | `ctrl_reg` |
| ← | `hdr_formation` | `hdr_is_busy` |
| ← | `axis_sif_arb` | `sif_gnt`、`sif_gnt_idx_arb` |
| ← | `u_dp_pkt_ts` | `sof_ptp` |
| → | `axis_sif_arb` | `arb_idle`、`sif_req` |
| → | `u_config_ram` | `cfg_ram_rd_en`、`cfg_ram_wr_en`、`cfg_ram_wrdata`、`w_cfg_ram_addr` |
| → | `dp_data_inst` | `crc_in`、`cur_pkt_len`、`pkt_len_en`、`sif_gnt_idx_r`、`sif_tlast_done` |
| → | `hdr_formation` | `hdr_trigger`、`hif_tuser`、`w_hdr_type`、`wr_imm_be`、`wr_imm_pkt_be` |
| → | `u_dp_pkt_ts` | `ram_rd`、`sif_gnt_idx_r` |
| → | `u_reg_map` | `stat_reg` |

### 宣告

```systemverilog
L93   logic [N_HOST-1:0]  pkt_len_en;
L94   logic [N_HOST-1:0]  sif_tlast_done;
L96   logic [W_CNT-1:0]   cur_pkt_len;
L98   logic [W_CNT-1:0]   unsync_cnt [N_HOST];
L100  logic [W_INPT-1:0]  sif_gnt_idx_r;
L104  logic [N_INPT-1:0]  sif_tlast [N_HOST];
L105  logic [N_HOST-1:0]  unsync;
L106  logic [N_HOST-1:0]  hif_not_busy_soon;
L108  logic [31:0]       crc_in;
L109  logic [31:0]       crc_out [N_HOST];
L110  logic [W_INPT-1:0] crc_idx [N_HOST];
L111  logic [N_HOST-1:0] crc_valid;
L120      logic [31:0] ctrl_reg [dp_pkt_nctrl];
L121      logic [31:0] stat_reg [dp_pkt_nstat];
L199  logic [79:0] sof_ptp;
L202  logic        ram_rd;
L240  logic [31:0] cfg_ram_data;
L242  logic [8:0]  w_cfg_ram_addr;
L243  logic        cfg_ram_rd_valid;
L244  logic        cfg_ram_wr_en;
L245  logic        cfg_ram_rd_en;
L246  logic [31:0] cfg_ram_wrdata;
L528  logic  [W_USER-1:0] hif_tuser;
L546  logic [N_INPT-1:0]     sif_req;
L547  logic [N_INPT-1:0]     sif_gnt;
L549  logic [W_INPT_IDX-1:0] sif_gnt_idx_arb;
L570  logic              hdr_is_busy;
L581  logic              arb_idle;
```

### 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv)）：

```systemverilog
L144      assign w_dev_udp_port  [i] = ctrl_reg[dp_pkt_dev_udp_port][15:0];

L145      assign vp_mask         [i] = ctrl_reg[dp_pkt_vip_mask];

L146      assign eth_pkt_len     [i] = ctrl_reg[dp_pkt_len][7:0];

L147      assign crc_xor         [i] = ctrl_reg[dp_pkt_crc_xor];

L148      assign stat_reg        [0] = '0;

L269  assign w_cfg_ram_addr[8:4] = cfg_ram_addr[8:4];

L272      assign w_cfg_ram_addr[3:0] = (cfg_ram_addr[3:0] == 4'h0) ? 4'h6               :
L273                                   (cfg_ram_addr[3:0] == 4'h1) ? 4'h4               :
L274                                   (cfg_ram_addr[3:0] == 4'h2) ? 4'h2               :
L275                                   (cfg_ram_addr[3:0] == 4'h3) ? 4'h3               :
L276                                   (cfg_ram_addr[3:0] == 4'h4) ? 4'h0               :
L277                                   (cfg_ram_addr[3:0] == 4'h5) ? 4'h1               :
L278                                   (cfg_ram_addr[3:0] == 4'h6) ? 4'h5               :
L279                                   (cfg_ram_addr[3:0] == 4'h7) ? 4'hA               :
L280                                   (cfg_ram_addr[3:0] == 4'h8) ? 4'hB               :
L281                                   (cfg_ram_addr[3:0] == 4'h9) ? 4'h8               :
L282                                   (cfg_ram_addr[3:0] == 4'hA) ? 4'h9               :
L283                                   (cfg_ram_addr[3:0] == 4'hB) ? 4'hD               :
L284                                                                cfg_ram_addr[3:0];

L287      assign w_cfg_ram_addr[3:0] =(cfg_ram_addr[3:0] == 4'h0) ? 4'h6               :
L288                                  (cfg_ram_addr[3:0] == 4'h1) ? 4'h0               :
L289                                  (cfg_ram_addr[3:0] == 4'h2) ? 4'hC               :
L290                                  (cfg_ram_addr[3:0] == 4'h3) ? 4'h2 + buf_ptr[1:0]:
L291                                  (cfg_ram_addr[3:0] == 4'h4) ? 4'h1               :
L292                                  (cfg_ram_addr[3:0] == 4'h5) ? 4'h7               :
L293                                  (cfg_ram_addr[3:0] == 4'h6) ? 4'h8               :
L294                                  (cfg_ram_addr[3:0] == 4'h7) ? 4'h9               :
L295                                  (cfg_ram_addr[3:0] == 4'h8) ? 4'hA               :
L296                                  (cfg_ram_addr[3:0] == 4'h9) ? 4'hB               :
L297                                  (cfg_ram_addr[3:0] == 4'hA) ? 4'hD               :
L298                                                                cfg_ram_addr[3:0];

L460  always_ff @(posedge i_pclk) begin
L461    if (i_prst) begin
L462      sensor_is_1722b <= '0;
L463      sensor_is_md_disable <= '0;
L464    end
L465    else begin
L466      if (BUFFER_4K_REG) begin
L467        sensor_is_1722b[sif_gnt_idx_r]      <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h5)) ? cfg_ram_data[24] : sensor_is_1722b[sif_gnt_idx_r];
L468        sensor_is_md_disable[sif_gnt_idx_r] <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h9)) ? cfg_ram_data[16] : sensor_is_md_disable[sif_gnt_idx_r];
L469      end
L470      else begin
L471        sensor_is_1722b[sif_gnt_idx_r]      <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h2)) ? cfg_ram_data[24] : sensor_is_1722b[sif_gnt_idx_r];
L472        sensor_is_md_disable[sif_gnt_idx_r] <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hA)) ? cfg_ram_data[16] : sensor_is_md_disable[sif_gnt_idx_r];
L473      end
L474    end
L475  end

L479      always_ff @(posedge i_pclk) begin
L480        roce_buf_len        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h1)) ? cfg_ram_data[31:0] : roce_buf_len;
L481        roce_buf_inc        <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h2)) ? cfg_ram_data[25:0] : roce_buf_inc;
L482        roce_buf_start[24:0]<= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h3)) ? cfg_ram_data[31:7] : roce_buf_start[24:0];
L483        roce_buf_start[25]  <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h4)) ? cfg_ram_data[0]    : roce_buf_start[25];
L484        roce_buf_fixed_msb  <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h4)) ? {cfg_ram_data[31:1],1'b0} : roce_buf_fixed_msb;
L485        roce_dest_qp        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h5)) ? cfg_ram_data[23:0]  : roce_dest_qp;
L486        threshold_idx       <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h5)) ? cfg_ram_data[31:25] : threshold_idx;
L487        rkey                <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h6)) ? cfg_ram_data[31:0] : rkey;
L488        roce_buf_ptr_start  <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h7)) ? cfg_ram_data[27:16]: roce_buf_ptr_start;
L489        roce_buf_ptr_end    <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h7)) ? cfg_ram_data[11:0] : roce_buf_ptr_end;
L490        sif_ip_addr         <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h8)) ? cfg_ram_data[31:0] : sif_ip_addr;
L491        sif_udp_port        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h9)) ? cfg_ram_data[15:0] : sif_udp_port;
L492        sif_mac_addr[31:0]  <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hA)) ? cfg_ram_data[31:0] : sif_mac_addr[31:0];
L493        sif_mac_addr[47:32] <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hB)) ? cfg_ram_data[31:0] : sif_mac_addr[47:32];
L494        sif_tuser           <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hC)) ? cfg_ram_data[W_USER-1:0] : sif_tuser;
L495      end

L498      always_ff @(posedge i_pclk) begin
L499        roce_buf_len        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h1)) ? cfg_ram_data[31:0] : roce_buf_len;
L500        roce_dest_qp        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h2)) ? cfg_ram_data[23:0]  : roce_dest_qp;
L501        threshold_idx       <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h2)) ? cfg_ram_data[31:25] : threshold_idx;
L502        roce_buf_fixed_msb  <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h3)) ? cfg_ram_data[31:0] : roce_buf_fixed_msb;
L503        roce_buf_start      <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h4)) ? cfg_ram_data[31:0] : roce_buf_start;
L504        rkey                <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h5)) ? cfg_ram_data[31:0] : rkey;
L505        roce_buf_mask       <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h6)) ? cfg_ram_data[3:0]  : roce_buf_mask;
L506        sif_mac_addr[31:0]  <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h7)) ? cfg_ram_data[31:0] : sif_mac_addr[31:0];
L507        sif_mac_addr[47:32] <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h8)) ? cfg_ram_data[31:0] : sif_mac_addr[47:32];
L508        sif_ip_addr         <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h9)) ? cfg_ram_data[31:0] : sif_ip_addr;
L509        sif_udp_port        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hA)) ? cfg_ram_data[15:0] : sif_udp_port;
L510        sif_tuser           <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hB)) ? {cfg_ram_data[3], cfg_ram_data[2:0], 1'b0, cfg_ram_data[15:4]} : sif_tuser;
L511      end

L516  assign ram_rd = (roce_state == ROCE_IDLE) && tlast_aligned;

L534  assign hif_tuser       = eth_ram_data[112+:W_USER];

L605  always_ff @(posedge i_pclk) begin
L606    if (i_prst) begin
L607      sif_data_pending_r <= '0;
L608    end
L609    else if (fsm_preempt || pkt_commit) begin
L610      sif_data_pending_r <= sif_data_pending_r & ~sif_gnt_r;
L611    end
L612    else if (fsm_grant) begin
L613      sif_data_pending_r <= sif_data_pending_r | sif_gnt;
L614    end
L615    else if (overlap_fsm_active && !i_axis_tvalid[sif_gnt_idx_r]) begin
L616      sif_data_pending_r <= sif_data_pending_r & ~sif_gnt_r;
L617    end
L618    else if (overlap_fsm_active && sif_req[sif_gnt_idx_r]) begin
L619      sif_data_pending_r <= sif_data_pending_r | sif_gnt_r;
L620    end
L621  end
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L144](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L144-L144)、[L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L145-L145)、[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L146-L146)、[L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L147-L147)、[L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L148-L148)、[L269](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L269-L269)、[L272](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L272-L284)、[L287](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L287-L298)、[L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L460-L475)、[L479](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L479-L495)、[L498](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L498-L511)、[L516](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L516-L516)、[L534](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L534-L534)、[L605](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L605-L621)
