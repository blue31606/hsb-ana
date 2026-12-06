# `axis_mask`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) › [`axis_mask`](axis_mask.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_mask`](axis_mask.md)。

## 概要

對封包開頭的前 `MASK_CYCLES` 拍套用遮罩：`STATE_MASK` 時每拍把 `i_mask` 的第 `cnt` 段依參數 `OP` 做 OR / AND / XOR 到 `tdata`，`cnt` 每拍加一；數完後（封包還沒結束）進 `STATE_SEND` 原樣通過，看到 `tlast` 回 `STATE_MASK` 並把 `cnt` 清 0，等下一個封包。`i_mask_en` 為 0 時完全不改資料。常用來改寫 header 欄位（例如把某些位元強制成固定值）。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata` |
| ← | `其他（輸入埠）` | `i_mask`、`i_mask_en` |
| → | `o_axis_tx_*（輸出埠）` | `o_axis_tx_tdata` |

### 原始碼

**宣告**

```systemverilog
L49   logic [MASK_CYCLES*DWIDTH-1:0] mask;
L63   logic [W_MASK_CYCLES-1:0] cnt;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv)）

```systemverilog
L50   assign mask = {'0,i_mask};

L66   always_comb begin
L67     mask_state_nxt = mask_state;
L68     case (mask_state)
L69       STATE_MASK: begin
L70         if (i_axis_rx_tvalid && i_axis_tx_tready && i_mask_en) begin
L71           mask_state_nxt = ((cnt >= (MASK_CYCLES-1)) && (!i_axis_rx_tlast)) ? STATE_SEND : STATE_MASK;
L72         end
L73       end
L74       STATE_SEND: begin
L75         if (i_axis_rx_tvalid && i_axis_tx_tready && i_axis_rx_tlast) begin
L76           mask_state_nxt = STATE_MASK;
L77         end
L78       end
L79       default: begin
L80         mask_state_nxt = STATE_MASK;
L81       end
L82     endcase
L83   end

L87   always_comb begin
L88     o_axis_tx_tdata = i_axis_rx_tdata;
L89     if ((mask_state == STATE_MASK) && i_mask_en) begin
L90       if (OP == "OR") begin
L91         o_axis_tx_tdata |= mask[cnt*DWIDTH+:DWIDTH];
L92       end
L93       else if (OP == "AND") begin
L94         o_axis_tx_tdata &= mask[cnt*DWIDTH+:DWIDTH];
L95       end
L96       else begin
L97         o_axis_tx_tdata ^= mask[cnt*DWIDTH+:DWIDTH];
L98       end
L99     end
L100  end

L102  always_ff @(posedge clk) begin
L103    if (rst) begin
L104      mask_state <= STATE_MASK;
L105      cnt        <= '0;
L106    end
L107    else begin
L108      mask_state   <= mask_state_nxt;
L109      if (i_axis_rx_tvalid && o_axis_rx_tready && i_mask_en) begin
L110        cnt          <= ((mask_state == STATE_SEND) || (i_axis_rx_tlast)) ? '0 : cnt + 1'b1;
L111      end
L112    end
L113  end

L116  assign o_axis_rx_tready = i_axis_tx_tready;

L117  assign o_axis_tx_tvalid = i_axis_rx_tvalid;

L118  assign o_axis_tx_tuser  = i_axis_rx_tuser;

L119  assign o_axis_tx_tlast  = i_axis_rx_tlast;

L120  assign o_axis_tx_tkeep  = i_axis_rx_tkeep;
```

行號連結：[L50](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv#L50-L50)、[L66](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv#L66-L83)、[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv#L87-L100)、[L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv#L102-L113)、[L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv#L116-L116)、[L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv#L117-L117)、[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv#L118-L118)、[L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv#L119-L119)、[L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_mask.sv#L120-L120)

</details>
