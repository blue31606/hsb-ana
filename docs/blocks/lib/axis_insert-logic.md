# `axis_insert`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](../eth_pkt/README.md) › [`axis_insert`](axis_insert.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](axis_insert-logic.svg)](axis_insert-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata` |
| ← | `其他（輸入埠）` | `i_insert_data` |
| → | `o_axis_tx_*（輸出埠）` | `o_axis_tx_tdata` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv)）：

```systemverilog
L108  always_ff @(posedge clk) begin
L109    if (rst) begin
L110      r_axis_tdata <= '0;
L111    end
L112    else if (o_axis_rx_tready) begin
L113      r_axis_tdata <= i_axis_rx_tdata;
L114    end
L115  end

L155      assign d_reg_data       = {i_axis_rx_tdata[OFFSET_NEXT_CYCLE-1:0], r_axis_tdata[AXI_DWIDTH-1:OFFSET_NEXT_CYCLE]};

L160      assign d_data_insert = {i_insert_data[VAL_BITS-1:0], i_axis_rx_tdata[BIT_OFFSET-1:0]};

L166      assign d_insert_data = {i_axis_rx_tdata[LAST_BITS-1:0], i_insert_data[INSERT_WIDTH-1-:LAST_BITS]};

L172      assign d_insert_full = {i_insert_data[VAL_BITS+(i_cnt*AXI_DWIDTH)+:AXI_DWIDTH]};

L178      assign d_insert_last = {i_axis_rx_tdata[LAST_BITS-1:0], i_insert_data[INSERT_WIDTH-1-:LAST_BITS]};

L184      assign d_data_insert_data = {i_axis_rx_tdata[AXI_DWIDTH-INSERT_WIDTH-1:BIT_OFFSET],i_insert_data,i_axis_rx_tdata[BIT_OFFSET-1:0]};

L189    assign d_data             = (!effective_enable) ? i_axis_rx_tdata :
L190                                (INSERT_IS_FIRST_CYCLE) ?
L191                                  (INSERT_IS_ENCAPSULATED) ? d_data_insert_data : d_data_insert
L192                                : i_axis_rx_tdata;

L196  always_comb begin
L197    case (data_state)
L198      S_DATA             : tdata = d_data;
L199      S_DATA_INSERT      : tdata = d_data_insert;
L200      S_INSERT_FULL      : tdata = d_insert_full;
L201      S_INSERT_LAST      : tdata = d_insert_last;
L202      S_INSERT_DATA      : tdata = d_insert_data;
L203      S_REG_DATA         : tdata = d_reg_data;
L204      S_REG_PAD          : tdata = d_reg_pad;
L205      S_DATA_INSERT_DATA : tdata = d_data_insert_data;
L206      default            : tdata = i_axis_rx_tdata;
L207    endcase
L208  end

L317  assign o_axis_tx_tdata  = tdata;
```

行號連結：[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L108-L115)、[L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L155-L155)、[L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L160-L160)、[L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L166-L166)、[L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L172-L172)、[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L178-L178)、[L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L184-L184)、[L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L189-L192)、[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L196-L208)、[L317](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L317-L317)
