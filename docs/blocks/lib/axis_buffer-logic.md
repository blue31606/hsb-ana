# `axis_buffer`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](axis_buffer-logic.svg)](axis_buffer-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_axis_in_gearbox` | `gbx_axis_tkeep` |
| ← | `u_pkt_cnt_sync` | `in_pkt_cnt_gray_sync` |
| ← | `latency_buffer` | `latency_offset_out`、`rdval_latency` |
| ← | `latency_buffer` | `latency_offset_out`、`rdval_latency` |
| ← | `u_axis_reg` | `reg_axis_tkcnt` |
| → | `u_pkt_cnt_sync` | `in_pkt_cnt_gray_r` |
| → | `u_latency_cdc` | `latency_cnt` |
| → | `u_axis_out_gearbox` | `reg_axis_tkeep` |

## 宣告

```systemverilog
L84   logic   [(CENTER_WIDTH/8)-1:0]        gbx_axis_tkeep;
L233  logic  [PKT_CNT_WIDTH-1:0]            in_pkt_cnt_gray_sync;
L285        logic [PKT_CNT_WIDTH-1:0] in_pkt_cnt_gray_r;
L337  logic [LATENCY_CNT_WIDTH-1:0] latency_cnt, latency_cnt_sync;
L338  logic [LATENCY_CNT_WIDTH-1:0] latency_offset_in, latency_offset_out;
L342  logic rdval_latency;
L463  logic   [(CENTER_WIDTH/8)-1:0]        reg_axis_tkeep;
L464  logic   [CENTER_KEEP_CNT_WIDTH-1:0]   reg_axis_tkcnt;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv)）：

```systemverilog
L200  always_comb begin
L201    gbx_axis_tkcnt = '0;
L202    for (i=0;i<(CENTER_WIDTH/8);i=i+1) begin
L203      if (gbx_axis_tkeep[i]) begin
L204        gbx_axis_tkcnt = i;
L205      end
L206    end
L207  end

L292        always_ff @(posedge in_clk) begin
L293          if (in_rst) begin
L294            in_pkt_cnt_gray_r <= '0;
L295          end
L296          else begin
L297            in_pkt_cnt_gray_r <= in_pkt_cnt_gray;
L298          end
L299        end

L311        assign packet_available = (in_pkt_cnt_gray_sync != out_pkt_cnt_gray_nxt);

L367      always_ff @(posedge out_clk) begin
L368        if (out_rst) begin
L369          wait_latency   <= 1'b0;
L370          latency_cnt    <= '0;
L371        end
L372        else begin
L373          if (fifo_empty) begin
L374            wait_latency <= 1'b1;
L375          end
L376          else if (out_pkt_done) begin
L377            wait_latency <= 1'b1;
L378          end
L379          else if (!rdval_latency && (latency_cnt >= LATENCY_CNT)) begin
L380            wait_latency <= 1'b0;
L381          end
L382  
L383          latency_cnt  <= fifo_empty                   ? '0 :                 // 1st pkt
L384                          rdval_latency                ? latency_offset_out : // after 1st pkt
L385                          (latency_cnt >= LATENCY_CNT) ? LATENCY_CNT :
L386                                                         latency_cnt + 8'h1;
L387        end
L388      end

L449        assign latency_cnt_sync = latency_cnt;

L517  always_comb begin
L518    reg_axis_tkeep = '0;
L519    for (j=0;j<(CENTER_WIDTH/8);j=j+1) begin
L520      if (j<=reg_axis_tkcnt) begin
L521        reg_axis_tkeep[j] = 1'b1;
L522      end
L523    end
L524  end
```

行號連結：[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L200-L207)、[L292](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L292-L299)、[L311](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L311-L311)、[L367](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L367-L388)、[L449](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L449-L449)、[L517](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L517-L524)
