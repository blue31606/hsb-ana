# `axis_to_vec`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_to_vec`](axis_to_vec.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](axis_to_vec-logic.svg)](axis_to_vec-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tvalid` |
| ← | `其他（輸入埠）` | `i_done` |
| → | `其他（輸出埠）` | `o_busy`、`o_byte_cnt`、`o_data`、`o_valid` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv)）：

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

L179      assign byte_incr = $countones(i_axis_rx_tkeep[0+:(DATA_WIDTH/8)]);

L185      assign byte_incr = $countones(i_axis_rx_tkeep);

L190  assign o_valid = ((a2v_state == A2V_WAIT) || (a2v_state == A2V_HOLD) || (early_pkt_r));

L191  assign o_busy = busy_r;

L192  assign o_byte_cnt = byte_cnt;

L193  assign o_data = w_data[DATA_WIDTH-1:0];
```

行號連結：[L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L71-L78)、[L81](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L81-L93)、[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L98-L98)、[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L104-L138)、[L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L179-L179)、[L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L185-L185)、[L190](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L190-L190)、[L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L191-L191)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L192-L192)、[L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L193-L193)
