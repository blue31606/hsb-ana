# `axis_remove`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_remove`](axis_remove.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](axis_remove-logic.svg)](axis_remove-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata` |
| → | `其他（輸出埠）` | `o_removed_data` |
| → | `u_axis_reg` | `tdata` |

## 宣告

```systemverilog
L154  logic [AXI_DWIDTH-1:0] tdata;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv)）：

```systemverilog
L124  always_ff @(posedge clk) begin
L125    if (rst) begin
L126      r_axis_tdata[0] <= '0;
L127      r_axis_tuser    <= '0;
L128      r_axis_tkeep    <= '0;
L129      for (i = 1; i < R_CYCLES; i = i + 1) begin
L130        r_axis_tdata[i] <= '0;
L131      end
L132    end
L133    else if (axis_tready && i_axis_rx_tvalid) begin
L134      r_axis_tdata[0] <= i_axis_rx_tdata;
L135      r_axis_tuser    <= i_axis_rx_tuser;
L136      r_axis_tkeep    <= i_axis_rx_tkeep;
L137      for (i = 1; i < R_CYCLES; i = i + 1) begin
L138        r_axis_tdata[i] <= r_axis_tdata[i-1];
L139      end
L140    end
L141  end

L182    assign d_idle             = i_axis_rx_tdata;

L190      assign d_reg_steady     = i_axis_rx_tdata;

L194      assign d_reg_steady     = {i_axis_rx_tdata[0+:VAL_BITS_SECOND_HALF], r_axis_tdata[0][VAL_BITS_SECOND_HALF+:VAL_BITS_NEXT_CYCLE]};

L203      assign d_reg_first        = {i_axis_rx_tdata[BIT_OFFSET_NEXT_CYCLE+:VAL_BITS_SECOND_HALF], r_axis_tdata[R_CYCLES-1][0+:BIT_OFFSET]};

L209      assign d_reg_first_encap  = {i_axis_rx_tdata[0+:VAL_BITS_SECOND_HALF], r_axis_tdata[0][AXI_DWIDTH-1-:BIT_OFFSET_FIRST_SECOND_HALF], r_axis_tdata[R_CYCLES-1][0+:BIT_OFFSET]};

L220  always_comb begin
L221    case (data_state)
L222      S_REG_FILL        : tdata = (effective_enable || fill_last_pending) ? d_reg_fill : d_idle;
L223      S_REG             : tdata = d_reg;
L224      S_REG_FIRST       : tdata = d_reg_first;
L225      S_REG_FIRST_ENCAP : tdata = d_reg_first_encap;
L226      S_REG_STEADY      : tdata = d_reg_steady;
L227      S_REG_EMPTY       : tdata = d_reg_empty;
L228      S_REG_LAST        : tdata = (effective_enable || pending_output) ? d_reg_last : d_idle;
L229      default           : tdata = d_reg_fill;
L230    endcase
L231  end

L239      always_ff @(posedge clk) begin
L240        if (rst) begin
L241          r_removed_data <= '0;
L242        end
L243        else if (axis_tready) begin
L244          if (effective_enable && is_fill_first_cycle_remove) begin
L245            r_removed_data <= i_axis_rx_tdata[BIT_OFFSET+:REMOVE_WIDTH];
L246          end else if (capture_removed_data || (REMOVE_IS_FIRST_CYCLE && REMOVE_IS_MULTI_CYCLE && data_state == S_REG && i_axis_rx_tvalid)) begin
L247            r_removed_data <= r_axis_tdata_flat[BIT_OFFSET+:REMOVE_WIDTH];
L248          end else if (!effective_enable)
L249          begin
L250            r_removed_data <= '0;
L251          end
L252        end
L253      end

L411      assign o_axis_tx_tdata  = tdata;

L421  assign o_removed_data = r_removed_data;
```

行號連結：[L124](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L124-L141)、[L182](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L182-L182)、[L190](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L190-L190)、[L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L194-L194)、[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L203-L203)、[L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L209-L209)、[L220](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L220-L231)、[L239](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L239-L253)、[L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L411-L411)、[L421](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L421-L421)
