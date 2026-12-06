# `packetizer_top`：輸入接收・SOF 偵測・背壓

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **輸入接收・SOF 偵測・背壓**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形），pkt_active・last_buf・pack_tready。回到模組頁：[`packetizer_top`](README.md)。

## 概要

接收 SIF 的 beat：偵測 frame 的第一拍（SOF）、追蹤 `pkt_active` 與 `last_buf`（已進入 VP 的 frame 結尾數），VP FIFO 快滿時拉低 `pack_tready` 停止讀入。

## 相關

| 對象 | 關係 |
|---|---|
| [排程 FSM](packetizer-prog.md) | 收到的 beat（buf_rd_val） |

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_*（輸入埠）` | `i_axis_tdata`、`i_axis_tlast`、`i_axis_tuser` |
| ← | `u_eof_sync` | `out_is_last_sync` |
| ← | `packetizer_static_inst` | `w_vp_almost_full`、`w_vp_is_empty` |
| ← | `packetizer_inst` | `w_vp_almost_full`、`w_vp_is_empty` |
| ← | `bypass_vp` | `w_vp_almost_full`、`w_vp_is_empty` |

### 原始碼

**宣告**

```systemverilog
L200  logic        out_is_last_sync;
L333  logic [VP_COUNT-1:0]        w_vp_almost_full;
L334  logic [VP_COUNT-1:0]        w_vp_is_empty;
```

**用到上面訊號的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv)）

```systemverilog
L202  always_ff @(posedge i_sclk) begin
L203    if (i_srst) begin
L204      pkt_active     <= '0;
L205      sif_tvalid_cnt <= '0;
L206      sif_psn        <= '0;
L207      last_buf       <= '0;
L208      last_tready    <= '0;
L209    end
L210    else begin
L211      last_buf       <= last_buf + in_is_last - out_is_last_sync;
L212      pkt_active     <= (i_axis_tvalid && !pkt_active && o_axis_tready) ? !(i_axis_tlast && o_axis_tready) :
L213                        (i_axis_tvalid && i_axis_tlast && o_axis_tready) ? '0:
L214                        pkt_active;
L215      sif_tvalid_cnt <= (i_axis_tvalid) ? sif_tvalid_cnt + 1'b1 : sif_tvalid_cnt;
L216      sif_psn        <= (in_is_last) ? sif_psn + 1'b1 : sif_psn;
L217      last_tready    <= !((last_buf == 2'b10) || ((last_buf == 2'b01) && in_is_last));
L218    end
L219  end

L221  assign in_is_last = (i_axis_tvalid && i_axis_tlast && o_axis_tready);

L267  assign inp_tuser = (W_USER<2) ? {1'b0,i_axis_tuser} : i_axis_tuser;

L373  always @ (posedge i_sclk) begin
L374    if (i_srst) begin
L375      pack_din        <= '0;
L376      pack_tlast      <= '0;
L377      pack_stall      <= '0;
L378      pack_tuser      <= '0;
L379      state           <= PACK_IDLE;
L380      state_prev      <= PACK_IDLE;
L381      cnt             <= '0;
L382      pack_dvalid     <= '0;
L383      latency_cnt     <= '0;
L384      r_pack_tready   <= '0;
L385    end
L386    else begin
L387      pack_din      <= (buf_rd_val) ? i_axis_tdata : '0;
L388      pack_tuser    <= (buf_rd_val) ? buf_tuser : pack_tuser;
L389      pack_tlast    <= (buf_rd_val) ? i_axis_tlast : pack_tlast;
L390      pack_stall    <= (!ld_nxt && (state != PACK_IDLE));
L391      state         <= state_nxt;
L392      state_prev    <= state;
L393      cnt           <= cnt_nxt;
L394      pack_dvalid   <= (state == PACK_IDLE)      ? buf_rd_val                               :
L395                        (pad_state)               ? '1                                       :
L396                        (state == PACK_DELAY)     ? '0                                       :
L397                                                    (buf_rd_val && !buf_bypass) || (!ld_nxt) ;
L398      latency_cnt   <= ((state == PACK_WAIT) || (state == PACK_WAIT2)) ? latency_cnt + 1'b1 : '0;
L399      r_pack_tready <= pack_tready;
L400    end
L401  end

L406  always_comb begin
L407    state_nxt = state;
L408    case(state)
L409      PACK_IDLE: begin
L410        state_nxt = (!buf_bypass && buf_rd_val) ?
L411                          (latency == '0) ? (i_axis_tlast && (max_addr == '0)) ? PACK_IDLE : PACK_RUN : // Check for End of Frame
L412                                PACK_WAIT     :  // Add Latency if needed
L413                    (buf_rd_val && buf_tuser[1] && !bypass_packetizer && pad_enable) ? // Only Pad to 64 Bytes if packetizer is enabled
L414                      ((cnt[PAD_WIDTH:0] == (PAD_CYCLES-1)) && !NO_PAD && (!pack_dvalid) ||
L415                       (cnt[PAD_WIDTH:0] == (PAD_CYCLES-2)) && !NO_PAD && (pack_dvalid)    ) ? PACK_IDLE : PACK_PAD : // Pad if needed
L416                    (buf_rd_val && i_axis_tlast) ? PACK_IDLE :
L417                                   PACK_IDLE;
L418      end
L419      PACK_WAIT: begin
L420        state_nxt = (latency_cnt == (latency-1)) ? PACK_RUN : PACK_WAIT;
L421      end
L422      PACK_RUN: begin
L423        state_nxt = (buf_rd_val && (i_axis_tlast || buf_tuser[1]) || ((ram_rd_addr == max_addr) && pack_tlast)) ? // End of Frame or Line
L424                        (latency != '0)          ? PACK_WAIT2                     :
L425                        (ram_rd_addr < max_addr) ? PACK_PATTERN                   :
L426                        (cnt[PAD_WIDTH:0] == (PAD_CYCLES-2) && !NO_PAD) || !pad_enable ? PACK_IDLE  :
L427                                                                              PACK_PAD    :
L428                                                    PACK_RUN   ;
L429      end
L430      PACK_WAIT2: begin
L431        state_nxt =  (latency_cnt == (latency-1))     ?
L432                           (ram_rd_addr < max_addr)                    ? PACK_PATTERN:
L433                           (cnt[PAD_WIDTH:0] == (PAD_CYCLES-2) && !NO_PAD) || !pad_enable ? PACK_IDLE  :
L434                                                                                  PACK_PAD
L435                              : PACK_WAIT2;
L436      end
L437      PACK_PATTERN: begin
L438        state_nxt = (ram_rd_addr < max_addr)                    ? PACK_PATTERN:
L439                    (cnt[PAD_WIDTH:0] == (PAD_CYCLES-2) && !NO_PAD) || !pad_enable ? PACK_IDLE  :
L440                                                                              PACK_PAD    ;
L441      end
L442      PACK_PAD: begin
L443        state_nxt = (cnt[PAD_WIDTH:0] == (PAD_CYCLES-2) && !NO_PAD) || !pad_enable ? PACK_IDLE : PACK_PAD;
L444      end
L445      PACK_DELAY: begin
L446        state_nxt = ((cnt >= PACK_LATENCY) && (state_prev == PACK_DELAY)) ? PACK_IDLE : PACK_DELAY;
L447      end
L448      default: begin
L449        state_nxt = PACK_IDLE;
L450      end
L451    endcase
L452  end

L597  assign pack_tready   = !(|w_vp_almost_full);
```

行號連結：[L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L202-L219)、[L221](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L221-L221)、[L267](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L267-L267)、[L373](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L373-L401)、[L406](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L406-L452)、[L597](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L597-L597)

</details>
