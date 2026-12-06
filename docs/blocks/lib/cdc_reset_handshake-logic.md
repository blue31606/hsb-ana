# `cdc_reset_handshake`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`pulse_sync`](pulse_sync.md) › [`cdc_reset_handshake`](cdc_reset_handshake.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`cdc_reset_handshake`](cdc_reset_handshake.md)。

## 概要

讓跨時脈元件的兩端都確定對方已離開 reset 才開始動作的四步握手。目的端離開 reset 後、看不到來源端 ready 時先送 `dest_ack`；來源端（經同步）看到 ack 就送 `src_ready`；目的端看到 `src_ready` 時設 `dest_ready`（= `o_dst_init_done`）並收回 ack；來源端看到 `dest_ready` 後收回 `src_ready`，並得到自己的 init_done。`src_gate` / `dest_gate` 確保每個步驟只做一次。`dc_fifo_generic`、`pulse_sync` 等以它的 init_done 作為開始動作的條件。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `dst_ack_to_src_sync` | `dest_ack_sync` |
| ← | `src_ready_to_dst_sync` | `src_ready_sync` |
| → | `dst_ack_to_src_sync` | `dest_ack` |
| → | `dst_ready_to_src_sync` | `dest_ready` |
| → | `其他（輸出埠）` | `o_dst_init_done` |
| → | `src_ready_to_dst_sync` | `src_ready` |

### 原始碼

**宣告**

```systemverilog
L46   logic dest_ready;
L47   logic dest_ready_sync;
L49   logic dest_ack;
L50   logic dest_ack_sync;
L52   logic src_ready;
L53   logic src_ready_sync;
L60   logic src_gate;
L107  logic dest_gate;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv)）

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

L101  assign o_src_init_done = src_gate & dest_ready_sync;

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

行號連結：[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L84-L98)、[L101](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L101-L101)、[L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L120-L137)、[L139](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L139-L139)

</details>
