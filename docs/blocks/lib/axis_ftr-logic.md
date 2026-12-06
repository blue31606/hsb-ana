# `axis_ftr`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › [`axis_ftr`](axis_ftr.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_ftr`](axis_ftr.md)。

## 概要

決定要附加在封包尾端的 footer 位元組怎麼對齊。最後一個 beat（`tlast`）且 `i_ftr_en` 時，footer 依該 beat 已用的 byte 數 `idx` 左移 `idx×8` bit，接在資料後面；若同一 beat 放不下，狀態機進 `APPEND_FTR`，下一拍再把剩下的部分右移 `r_idx×8` bit 送出（多出一個 beat）。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_ftr` |

### 原始碼

**宣告**

```systemverilog
L51   logic [NXT_KEEP_W-1:0]     tkeep_final;   //tkeep track for first cycle of ftr+tlast
L52   logic [NXT_KEEP_W-1:0]     r_tkeep;
L67   logic [9:0]             idx;
L68   logic [9:0]             r_idx;
L69   logic [DWIDTH-1:0]      ftr;
L70   logic                   ftr_en_seen;
L71   logic                   incr_state;
L72   logic                   is_done;
L73   logic [7:0]             cnt;
L74   logic                   data_not_zero;
L75   logic                   data_not_zero_cmb;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv)）

```systemverilog
L54   assign tkeep_final = (TKEEP_VAL | (i_axis_rx_tkeep << FTR_BYTES));

L79   always_comb begin
L80     idx = '0;
L81     for (i=0;i<W_KEEP;i=i+1) begin
L82       idx = idx + i_axis_rx_tkeep[i];
L83     end
L84   end

L86   always_comb begin
L87     append_state_nxt  = append_state;
L88     data_not_zero_cmb = data_not_zero;
L89     case (append_state)
L90       APPEND_IDLE: begin
L91         if (i_axis_rx_tlast && i_axis_rx_tvalid && i_ftr_en) begin
L92           append_state_nxt = (!i_ftr_val && !ftr_en_seen)  ? APPEND_WAIT  :
L93                               (is_done)                     ? APPEND_IDLE  :   // Sent in same cycle
L94                                                               APPEND_FTR   ;   // Needs extra cycles
L95           data_not_zero_cmb = (!i_ftr_val && !ftr_en_seen)  ? '1  :
L96                               (is_done)                     ? '1  :   // Sent in same cycle
L97                                                               '0  ;   // Needs extra cycles
L98         end
L99         else begin
L100          data_not_zero_cmb = '1;
L101        end
L102      end
L103      APPEND_WAIT: begin
L104        append_state_nxt = (i_ftr_val || ftr_en_seen) ? (is_done) ? APPEND_IDLE :
L105                                                                    APPEND_FTR  :
L106                                                                    APPEND_WAIT ;
L107        data_not_zero_cmb = (i_ftr_val || ftr_en_seen) ? (is_done) ? '1 :
L108                                                                     '0 :
L109                                                                     '1 ;
L110      end
L111      APPEND_FTR: begin
L112        append_state_nxt  = (r_tkeep[W_KEEP+:W_KEEP] == '0) ? APPEND_IDLE : APPEND_FTR;
L113        data_not_zero_cmb = (r_tkeep[W_KEEP+:W_KEEP] == '0) ? '1 : '0;
L114      end
L115      default: begin
L116        append_state_nxt  = APPEND_IDLE;
L117        data_not_zero_cmb = '1;
L118      end
L119    endcase
L120  end

L122  always_comb begin
L123    ftr = '0;
L124    if (((append_state == APPEND_IDLE) || (append_state == APPEND_WAIT)) && i_axis_rx_tlast && i_ftr_en) begin
L125      ftr = i_ftr << (idx << 3);
L126    end
L127    else if (append_state == APPEND_FTR) begin
L128      ftr = i_ftr >> (r_idx << 3);
L129    end
L130  end

L133  always_ff @(posedge clk) begin
L134    if (rst) begin
L135      append_state  <= APPEND_IDLE;
L136      r_idx         <= '0;
L137      r_tkeep       <= '0;
L138      ftr_en_seen   <= '0;
L139      cnt           <= '0;
L140      data_not_zero <= '1;
L141    end
L142    else begin
L143  
L144      if (o_axis_tx_tlast && i_axis_tx_tready) begin
L145        ftr_en_seen <= 1'b0;
L146      end
L147      else if (i_ftr_val) begin
L148        ftr_en_seen <= 1'b1;
L149      end
L150  
L151      if (incr_state) begin
L152        append_state <= append_state_nxt;
L153        data_not_zero <= data_not_zero_cmb;
L154      end
L155      if (append_state == APPEND_FTR) begin
L156        if (i_axis_tx_tready) begin
L157          r_tkeep  <= r_tkeep >> W_KEEP;
L158          cnt      <= cnt + 1'b1;
L159          r_idx    <= (cnt*W_KEEP) + (W_KEEP-idx);
L160        end
L161      end
L162      else begin
L163        r_tkeep  <= tkeep_final >> W_KEEP;
L164        cnt      <= 'd1;
L165        r_idx    <= (W_KEEP-idx);
L166      end
L167    end
L168  end

L170  assign incr_state       = (i_axis_tx_tready && (i_axis_rx_tvalid || o_axis_tx_tlast));

L171  assign is_done          = (tkeep_final[W_KEEP+:(NXT_KEEP_W-W_KEEP)] == '0);

L172  assign o_axis_rx_tready = (append_state == APPEND_WAIT) ? (incr_state && (append_state_nxt != APPEND_WAIT))                       :
L173                                                            (i_axis_tx_tready && (append_state_nxt == APPEND_IDLE))                 ;

L174  assign o_axis_tx_tuser  = i_axis_rx_tuser;

L175  assign o_axis_tx_tlast  = (append_state_nxt == APPEND_IDLE) && ((i_axis_rx_tlast && i_axis_rx_tvalid) || (append_state != APPEND_IDLE));

L176  assign o_axis_tx_tdata  = ((data_not_zero ? i_axis_rx_tdata : '0) | ftr);

L177  assign o_axis_tx_tkeep  = (append_state == APPEND_FTR)                      ? r_tkeep[0+:W_KEEP] :
L178                            (i_axis_rx_tlast && i_axis_rx_tvalid && i_ftr_en) ? tkeep_final[0+:W_KEEP]:
L179                                                                                i_axis_rx_tkeep;

L180  assign o_axis_tx_tvalid = ((append_state == APPEND_IDLE) && (append_state_nxt != APPEND_WAIT))        ? i_axis_rx_tvalid:
L181                            (append_state == APPEND_WAIT) && (i_ftr_val || ftr_en_seen) && (incr_state) ? 1'b1            :
L182                            (append_state == APPEND_FTR)                                                ? 1'b1            :
L183                                                                                                          1'b0            ;
```

行號連結：[L54](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L54-L54)、[L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L79-L84)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L86-L120)、[L122](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L122-L130)、[L133](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L133-L168)、[L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L170-L170)、[L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L171-L171)、[L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L172-L173)、[L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L174-L174)、[L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L175-L175)、[L176](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L176-L176)、[L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L177-L179)、[L180](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L180-L183)

</details>
