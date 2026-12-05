# `cdc_reset_handshake`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`pulse_sync`](pulse_sync.md) › [`cdc_reset_handshake`](cdc_reset_handshake.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](cdc_reset_handshake-logic.svg)](cdc_reset_handshake-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `dst_ack_to_src_sync` | `dest_ack_sync` |
| ← | `src_ready_to_dst_sync` | `src_ready_sync` |
| → | `dst_ack_to_src_sync` | `dest_ack` |
| → | `dst_ready_to_src_sync` | `dest_ready` |
| → | `其他（輸出埠）` | `o_dst_init_done` |
| → | `src_ready_to_dst_sync` | `src_ready` |

## 宣告

```systemverilog
L46   logic dest_ready;
L49   logic dest_ack;
L50   logic dest_ack_sync;
L52   logic src_ready;
L53   logic src_ready_sync;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv)）：

```systemverilog
L84   always_ff @(posedge src_clk) begin
L85     if (src_rst) begin
L86       src_gate  <= '0;
L87       src_ready <= '0;
L88     end
L89     else begin
L90       if (dest_ack_sync && !src_gate) begin
L91         src_ready <= '1;
L92         src_gate  <= '1;
L93       end
L94       if (dest_ready_sync) begin
L95         src_ready <= '0;
L96       end
L97     end
L98   end

L120  always_ff @(posedge dst_clk) begin
L121    if (dst_rst) begin
L122      dest_ready <= '0;
L123      dest_ack   <= '0;
L124      dest_gate  <= '0;
L125    end
L126    else begin
L127      if (!src_ready_sync && !dest_gate) begin
L128        dest_ack  <= '1;
L129        dest_gate <= '1;
L130      end
L131  
L132      if (src_ready_sync && dest_gate) begin
L133        dest_ready <= '1;
L134        dest_ack   <= '0;
L135      end
L136    end
L137  end

L139  assign o_dst_init_done = dest_ready;
```

行號連結：[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L84-L98)、[L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L120-L137)、[L139](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L139-L139)
