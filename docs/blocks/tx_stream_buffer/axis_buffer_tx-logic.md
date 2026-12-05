# `axis_buffer_tx`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › [`axis_buffer_tx`](axis_buffer_tx.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](axis_buffer_tx-logic.svg)](axis_buffer_tx-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_axis_in_gearbox` | `gbx_axis_tkeep` |
| ← | `u_pkt_cnt_sync` | `in_pkt_done_sync` |
| ← | `u_axis_reg` | `reg_axis_tkcnt` |
| → | `u_pkt_cnt_sync` | `in_pkt_done` |
| → | `u_axis_out_gearbox` | `reg_axis_tkeep` |

## 宣告

```systemverilog
L98   logic   [(CENTER_WIDTH/8)-1:0]        gbx_axis_tkeep;
L153  logic                                 in_pkt_done;
L260  logic                                 in_pkt_done_sync;
L302  logic   [(CENTER_WIDTH/8)-1:0]        reg_axis_tkeep;
L303  logic   [CENTER_KEEP_CNT_WIDTH-1:0]   reg_axis_tkcnt;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv)）：

```systemverilog
L225  always_comb begin
L226    gbx_axis_tkcnt = '0;
L227    for (i=0;i<(CENTER_WIDTH/8);i=i+1) begin
L228      if (gbx_axis_tkeep[i]) begin
L229        gbx_axis_tkcnt = i;
L230      end
L231    end
L232  end

L241  always_ff @(posedge in_clk) begin
L242    if (in_rst) begin
L243      in_pkt_done          <= '0;
L244      gbx_axis_tready      <= '0;
L245    end
L246    else begin
L247      in_pkt_done     <= fifo_wren && fifo_din[$left(fifo_din)];
L248      gbx_axis_tready <= 1'b1; //!fifo_afull;
L249    end
L250  end

L264  always_ff @(posedge out_clk) begin
L265    if (out_rst) begin
L266      pkt_cnt                 <= 'b0;
L267      cdc_tvalid_hold         <= '0;
L268      clear_to_send           <= '0;
L269    end
L270    else begin
L271      pkt_cnt              <= pkt_cnt + in_pkt_done_sync - out_pkt_done;
L272      cdc_tvalid_hold      <= cdc_axis_tvalid && !cdc_axis_tready; // Hold tvalid on next cycle
L273      clear_to_send        <= !WAIT2SEND      ? 1'b1                                :
L274                              (pkt_cnt == '0) ? (in_pkt_done_sync && !out_pkt_done) :
L275                              (pkt_cnt =='d1) ? !(!in_pkt_done_sync && out_pkt_done):
L276                                               1'b1;
L277    end
L278  end

L355  always_comb begin
L356    reg_axis_tkeep = '0;
L357    for (j=0;j<(CENTER_WIDTH/8);j=j+1) begin
L358      if (j<=reg_axis_tkcnt) begin
L359        reg_axis_tkeep[j] = 1'b1;
L360      end
L361    end
L362  end
```

行號連結：[L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L225-L232)、[L241](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L241-L250)、[L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L264-L278)、[L355](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L355-L362)
