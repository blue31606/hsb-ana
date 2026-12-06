# `axis_to_vec`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_to_vec`](axis_to_vec.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_to_vec`](axis_to_vec.md)。

## 概要

把一個 AXI-Stream 封包收成一個寬向量。第 `cnt` 拍的資料寫進 `data_buffer[cnt]`，`byte_cnt` 累加 `tkeep` 的 1 數。狀態機：`A2V_IDLE` 收資料；收滿 `D_CYCLES` 拍或看到 `tlast` 時，向量完成並拉 `o_valid`——`A2V_WAIT`（滿了但封包還沒完）或 `A2V_HOLD`（封包結束，等使用端）；使用端處理完回 `i_done` 後清除 buffer 回 IDLE；若使用端在封包還沒結束時就 done，進 `A2V_DONE` 丟掉其餘 beat 直到 `tlast`。封包短到第一拍就是 `tlast` 且 `i_done` 已成立時走 `early_pkt` 捷徑。`o_busy` 表示向量還沒被消化。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tvalid` |
| ← | `其他（輸入埠）` | `i_done` |
| → | `其他（輸出埠）` | `o_busy`、`o_byte_cnt`、`o_data`、`o_valid` |

### 原始碼

**宣告**

```systemverilog
L42   logic [CNT_WIDTH-1:0]         byte_cnt;
L43   logic [ $clog2(D_CYCLES):0]   cnt;
L44   logic                         pipe_incr;
L45   logic                         early_pkt;
L46   logic                         early_pkt_r;
L47   logic [ $clog2(W_KEEP)-1:0]   byte_incr;
L48   logic                         busy_r;
L49   logic                         clear_nxt;
L50   logic                         clear_r;
L64   logic [AXI_DWIDTH-1:0]            data_buffer [D_CYCLES];
L65   logic [(D_CYCLES*AXI_DWIDTH)-1:0] w_data;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv)）

```systemverilog
L71       always_ff @(posedge clk) begin
L72         if (rst) begin
L73           data_buffer[i] <= '0;
L74         end
L75         else begin
L76           data_buffer[i] <= (cnt == i) ? i_axis_rx_tdata : data_buffer[i];
L77         end
L78       end

L81       always_ff @(posedge clk) begin
L82         if (rst) begin
L83           data_buffer[i] <= '0;
L84         end
L85         else begin
L86           if (clear_r) begin
L87             data_buffer[i] <= '0;
L88           end
L89           else begin
L90             data_buffer[i] <= (cnt == i) ? i_axis_rx_tdata : data_buffer[i];
L91           end
L92         end
L93       end

L98   assign pipe_incr = (i_axis_rx_tvalid && (a2v_state == A2V_IDLE));

L104  always_comb begin
L105    a2v_state_nxt = a2v_state;
L106    early_pkt     = '0;
L107    case(a2v_state)
L108      A2V_IDLE:   begin
L109        if (i_axis_rx_tvalid) begin
L110          early_pkt     = (i_axis_rx_tlast && (i_done));
L111          a2v_state_nxt = (i_axis_rx_tlast && (i_done))  ? A2V_IDLE:
L112                          (i_axis_rx_tlast && (!i_done)) ? A2V_HOLD:
L113                          (cnt == D_CYCLES-1)            ? A2V_WAIT:
L114                                                           A2V_IDLE;
L115        end
L116        clear_nxt = (i_axis_rx_tlast && (i_done));
L117      end
L118      A2V_DONE: begin
L119        a2v_state_nxt = (i_axis_rx_tlast && i_axis_rx_tvalid) ? A2V_IDLE : A2V_DONE;
L120        clear_nxt     = (i_axis_rx_tlast && i_axis_rx_tvalid);
L121      end
L122      A2V_WAIT: begin
L123        a2v_state_nxt = (i_axis_rx_tlast && i_axis_rx_tvalid && i_done)  ? A2V_IDLE :
L124                        (i_axis_rx_tlast && i_axis_rx_tvalid && !i_done) ? A2V_HOLD :
L125                        (i_done)                                         ? A2V_DONE :
L126                                                                           A2V_WAIT ;
L127        clear_nxt = (i_axis_rx_tlast && i_axis_rx_tvalid && i_done);
L128      end
L129      A2V_HOLD: begin
L130        a2v_state_nxt = (i_done) ? A2V_IDLE : A2V_HOLD;
L131        clear_nxt     = (i_done);
L132      end
L133      default: begin
L134        a2v_state_nxt = A2V_IDLE;
L135        clear_nxt     = '0;
L136      end
L137    endcase
L138  end

L140  always_ff @(posedge clk) begin
L141    if (rst) begin
L142      a2v_state   <= A2V_IDLE;
L143      byte_cnt    <= '0;
L144      cnt         <= '0;
L145      early_pkt_r <= '0;
L146      busy_r      <= '0;
L147    end
L148    else begin
L149      a2v_state   <= a2v_state_nxt;
L150      clear_r     <= clear_nxt;
L151      early_pkt_r <= early_pkt;
L152      busy_r      <= (a2v_state_nxt != A2V_IDLE);
L153      if (pipe_incr) begin
L154        cnt      <= (early_pkt) ? '0 : cnt + 1'b1;
L155        byte_cnt <= (early_pkt_r) ? byte_incr : byte_incr + byte_cnt;
L156      end
L157      else if (early_pkt_r) begin
L158        byte_cnt <= '0;
L159        cnt      <= '0;
L160      end
L161      else if ((a2v_state_nxt == A2V_IDLE) && (a2v_state != A2V_IDLE)) begin
L162        byte_cnt <= '0;
L163        cnt      <= '0;
L164      end
L165    end
L166  end

L178      assign w_data = data_buffer[0][0+:DATA_WIDTH];

L179      assign byte_incr = $countones(i_axis_rx_tkeep[0+:(DATA_WIDTH/8)]);

L183        assign w_data[j*AXI_DWIDTH+:AXI_DWIDTH] = data_buffer[j];

L185      assign byte_incr = $countones(i_axis_rx_tkeep);

L189  assign o_axis_rx_tready = (a2v_state_nxt == A2V_IDLE) || (a2v_state_nxt == A2V_DONE) || (a2v_state_nxt == A2V_WAIT);

L190  assign o_valid = ((a2v_state == A2V_WAIT) || (a2v_state == A2V_HOLD) || (early_pkt_r));

L191  assign o_busy = busy_r;

L192  assign o_byte_cnt = byte_cnt;

L193  assign o_data = w_data[DATA_WIDTH-1:0];
```

行號連結：[L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L71-L78)、[L81](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L81-L93)、[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L98-L98)、[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L104-L138)、[L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L140-L166)、[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L178-L178)、[L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L179-L179)、[L183](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L183-L183)、[L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L185-L185)、[L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L189-L189)、[L190](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L190-L190)、[L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L191-L191)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L192-L192)、[L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L193-L193)

</details>
