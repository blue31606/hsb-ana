# `streaming_cdc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`streaming_cdc`](streaming_cdc.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`streaming_cdc`](streaming_cdc.md)。

## 概要

固定速率的跨時脈串流：來源端在目的端就緒（`dst_ready` 經 `u_dst_ready_sync` 同步）且 FIFO 未接近滿時寫入。有 `PHASE_INCREMENT` 設定時用相位累加器控制寫入速率：每拍加上增量，進位時才產生一次 `src_valid`，讓寫入速率等於目的端時脈的比例，FIFO 不會累積。目的端只要 FIFO 不空就讀（`fifo_rd_en = !fifo_empty`）。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_dst_ready_sync` | `dst_ready_sync` |
| ← | `u_dc_fifo_stub` | `fifo_aempty`、`fifo_afull`、`fifo_empty` |
| → | `u_dst_ready_sync` | `dst_ready` |
| → | `u_dc_fifo_stub` | `src_valid` |

### 原始碼

**宣告**

```systemverilog
L46   logic [PRECISION_BITS-1:0] phase_accumulator;
L48   logic src_valid;
L49   logic dst_ready;
L50   logic dst_ready_sync;
L52   logic fifo_afull;
L114  logic fifo_rd_en;
L115  logic fifo_empty;
L116  logic fifo_aempty;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv)）

```systemverilog
L56       always_ff @(posedge i_src_clk) begin
L57         if (i_src_rst) begin
L58           src_valid <= '0;
L59         end
L60         else begin
L61           src_valid <= dst_ready_sync && !fifo_afull;
L62         end
L63       end

L67       always_ff @(posedge i_src_clk) begin
L68         if (i_src_rst) begin
L69           phase_accumulator <= '0;
L70           src_valid         <= '0;
L71         end
L72         else begin
L73           if (dst_ready_sync && !fifo_afull) begin
L74             {src_valid, phase_accumulator} <= phase_accumulator + PHASE_INCREMENT;
L75           end
L76           else begin
L77             phase_accumulator <= '0;
L78             src_valid         <= '0;
L79           end
L80         end
L81       end

L89   always_ff @(posedge i_dst_clk) begin
L90     if (i_dst_rst) begin
L91       dst_ready <= '0;
L92     end
L93     else begin
L94       dst_ready <= '1;
L95     end
L96   end

L142  assign fifo_rd_en = !fifo_empty;
```

行號連結：[L56](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L56-L63)、[L67](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L67-L81)、[L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L89-L96)、[L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L142-L142)

</details>
