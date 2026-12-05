# `axis_hdr`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_hdr`](axis_hdr.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](axis_hdr-logic.svg)](axis_hdr-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_hdr` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv)）：

```systemverilog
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
```

行號連結：[L182](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv#L182-L226)
