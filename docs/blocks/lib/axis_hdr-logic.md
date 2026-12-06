# `axis_hdr`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_hdr`](axis_hdr.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_hdr`](axis_hdr.md)。

## 概要

在封包前面插入 header 的控制。封包第一拍（`i_axis_rx_tvalid && !is_packet`）時把 `i_hdr` 鎖進 `hdr`，並把 `is_packet` 設起來直到該包的 `tlast` 被接受；`r_axis_tuser` 在 FSM 啟動時取第一拍的 `tuser`。`append_state` 在下游 ready 時前進，`cnt` 計算目前送到 header 的第幾拍（回 IDLE 時清 0）。因為 header 讓資料往後錯位，原封包的 `tlast` 可能落在多出來的一拍：在非 HDR / IDLE 狀態看到輸入 `tlast` 就設 `tlast_flag`，並把錯位後的最後一拍 `tkeep`（`tkeep_final` 的上半）存在 `r_tkeep`，供多出的尾拍使用。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_hdr` |

### 原始碼

**宣告**

```systemverilog
L52   logic [W_KEEP*2-1:0] tkeep_final;   //tkeep for final 2 cycles
L53   logic [W_KEEP-1:0]   r_tkeep;
L55   logic                  hdr_axis_tvalid;
L56   logic                  hdr_axis_tlast;
L57   logic [DWIDTH-1:0]     hdr_axis_tdata;
L58   logic [W_KEEP-1:0]     hdr_axis_tkeep;
L59   logic [W_USER-1:0]     hdr_axis_tuser;
L60   logic                  hdr_axis_tready;
L66   logic                  tlast_flag;
L67   logic                  hdr_bypass;
L69   logic [W_USER-1:0] r_axis_tuser;
L70   logic [DWIDTH-1:0] r_axis_tdata;
L94   logic [HDR_WIDTH-1:0]  hdr;
L95   logic [CNT_WIDTH  :0]  cnt;
L96   logic                  start_fsm;
L97   logic                  start_fsm_buf;
L98   logic                  is_packet;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv)）

```systemverilog
L72   always_ff @(posedge clk) begin
L73     if (hdr_axis_tready) begin
L74       r_axis_tdata <= i_axis_rx_tdata;
L75     end
L76   end

L78   assign tkeep_final      = (TKEEP_VAL | (i_axis_rx_tkeep << VAL_BYTES));

L103      assign hdr_axis_tdata= (hdr_bypass)                     ? i_axis_rx_tdata:
L104                             (start_fsm_buf)                  ? {i_axis_rx_tdata[0+:HDR_PAD_BITS],hdr[cnt*DWIDTH+:HDR_DATA_BITS]}:
L105                             (append_state == APPEND_HDR_DATA)? {i_axis_rx_tdata[0+:HDR_PAD_BITS],hdr[cnt*DWIDTH+:HDR_DATA_BITS]}:
L106                             (append_state == APPEND_DATA)    ? {i_axis_rx_tdata[0+:HDR_PAD_BITS],r_axis_tdata[HDR_PAD_BITS+:HDR_DATA_BITS]}:
L107                             (append_state == APPEND_DATA_PAD)? {'0,r_axis_tdata[HDR_PAD_BITS+:HDR_DATA_BITS]}:
L108                                                                '0;

L111      assign hdr_axis_tdata= (hdr_bypass)                      ? i_axis_rx_tdata:
L112                             (start_fsm_buf)                   ? hdr[cnt*DWIDTH+:DWIDTH]:
L113                             (append_state == APPEND_HDR)      ? hdr[cnt*DWIDTH+:DWIDTH]:
L114                             (append_state == APPEND_HDR_DATA) ? {i_axis_rx_tdata[0+:HDR_PAD_BITS],hdr[cnt*DWIDTH+:HDR_DATA_BITS]}:
L115                             (append_state == APPEND_DATA)     ? {i_axis_rx_tdata[0+:HDR_PAD_BITS],r_axis_tdata[HDR_PAD_BITS+:HDR_DATA_BITS]}:
L116                             (append_state == APPEND_DATA_PAD) ? {'0,r_axis_tdata[HDR_PAD_BITS+:HDR_DATA_BITS]}:
L117                                                                '0;

L120      assign hdr_axis_tdata  = (hdr_bypass)                          ? i_axis_rx_tdata:
L121                                (start_fsm_buf)                       ? hdr[cnt*DWIDTH+:DWIDTH]:
L122                                (append_state == APPEND_HDR)          ? hdr[cnt*DWIDTH+:DWIDTH]:
L123                                (append_state == APPEND_DATA_EVEN)    ? {i_axis_rx_tdata}:
L124                                                                      '0;

L128  assign start_fsm = ((append_state == APPEND_IDLE) && (append_state_nxt != APPEND_IDLE));

L134  always_comb begin
L135    append_state_nxt = append_state;
L136    case (append_state)
L137      APPEND_IDLE: begin
L138        if (i_axis_rx_tvalid && i_hdr_en) begin
L139          append_state_nxt = (HDR_WIDTH < DWIDTH) ? APPEND_HDR_DATA  : APPEND_HDR       ;
L140        end
L141      end
L142      APPEND_HDR: begin
L143        if (HDR_DATA_BITS == DWIDTH) begin
L144          if (cnt == (HDR_CYCLES-1)) begin
L145            append_state_nxt = APPEND_DATA_EVEN;
L146          end
L147        end
L148        else begin
L149          if (cnt == (HDR_CYCLES-2)) begin
L150            append_state_nxt =  APPEND_HDR_DATA;
L151          end
L152        end
L153      end
L154      APPEND_HDR_DATA: begin
L155        if (i_axis_rx_tlast) begin
L156          append_state_nxt = (tkeep_final[W_KEEP+:W_KEEP] == '0) ? APPEND_IDLE : APPEND_DATA_PAD;
L157        end
L158        else begin
L159          append_state_nxt = APPEND_DATA;
L160        end
L161      end
L162      APPEND_DATA_EVEN: begin
L163        if (i_axis_rx_tlast) begin
L164          append_state_nxt = APPEND_IDLE;
L165        end
L166      end
L167      APPEND_DATA: begin
L168        if (i_axis_rx_tlast) begin
L169          append_state_nxt = (tkeep_final[W_KEEP+:W_KEEP] == '0) ? APPEND_IDLE : APPEND_DATA_PAD;
L170        end
L171      end
L172      APPEND_DATA_PAD: begin
L173        append_state_nxt = APPEND_IDLE;
L174      end
L175      default: begin
L176        append_state_nxt = APPEND_IDLE;
L177      end
L178    endcase
L179  end

L182  always_ff @(posedge clk) begin
L183    if (rst) begin
L184      hdr           <= '0;
L185      cnt           <= '0;
L186      append_state  <= APPEND_IDLE;
L187      tlast_flag    <= '0;
L188      r_tkeep       <= '0;
L189      start_fsm_buf <= '0;
L190      r_axis_tuser  <= '0;
L191      is_packet     <= '0;
L192    end
L193    else begin
L194      start_fsm_buf <= start_fsm && (!hdr_axis_tready);
L195      if (hdr_axis_tready) begin
L196        append_state <= append_state_nxt;
L197        if ((append_state == APPEND_IDLE) || (append_state_nxt == APPEND_IDLE)) begin
L198          cnt <= '0;
L199        end
L200        else begin
L201          cnt <= cnt + 1'b1;
L202        end
L203  
L204        if (i_axis_rx_tlast && i_axis_rx_tvalid && (append_state != APPEND_HDR) && (append_state != APPEND_IDLE)) begin
L205          tlast_flag <= 1'b1;
L206        end
L207        else if (append_state == APPEND_IDLE) begin
L208          tlast_flag <= 1'b0;
L209        end
L210  
L211        if (i_axis_rx_tlast) begin
L212          r_tkeep      <= tkeep_final[W_KEEP+:W_KEEP];
L213        end
L214      end
L215      if (i_axis_rx_tvalid && !is_packet) begin
L216        hdr          <= i_hdr;
L217        is_packet    <= !(i_axis_rx_tlast && o_axis_rx_tready);
L218      end
L219      else if (i_axis_rx_tvalid && i_axis_rx_tlast && o_axis_rx_tready && is_packet) begin
L220        is_packet <= '0;
L221      end
L222      if (start_fsm) begin
L223        r_axis_tuser  <= i_axis_rx_tuser;
L224      end
L225    end
L226  end

L228  assign hdr_bypass        = (append_state == APPEND_IDLE) && !i_hdr_en;

L231  assign hdr_axis_tvalid  = (hdr_bypass) ? i_axis_rx_tvalid : (append_state != APPEND_IDLE);

L232  assign hdr_axis_tuser   = ((hdr_bypass) || (append_state == APPEND_IDLE)) ? i_axis_rx_tuser : r_axis_tuser;

L233  assign hdr_axis_tlast   = (hdr_bypass) ? i_axis_rx_tlast  : (append_state_nxt == APPEND_IDLE && append_state != APPEND_IDLE);

L234  assign hdr_axis_tkeep   = (hdr_bypass) ? i_axis_rx_tkeep  :
L235                            (!hdr_axis_tlast)                 ? '1                            :
L236                            (append_state == APPEND_DATA_PAD) ? r_tkeep                       :
L237                                                                tkeep_final[0+:W_KEEP]        ;

L239  assign o_axis_rx_tready = (hdr_bypass)                  ? hdr_axis_tready :
L240                            (tlast_flag)                  ? '0              :
L241                            (append_state == APPEND_IDLE) ? '0              :
L242                            (append_state == APPEND_HDR)  ? '0              :
L243                                                            hdr_axis_tready ;
```

行號連結：[L72](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L72-L76)、[L78](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L78-L78)、[L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L103-L108)、[L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L111-L117)、[L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L120-L124)、[L128](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L128-L128)、[L134](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L134-L179)、[L182](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L182-L226)、[L228](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L228-L228)、[L231](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L231-L231)、[L232](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L232-L232)、[L233](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L233-L233)、[L234](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L234-L237)、[L239](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L239-L243)

</details>
