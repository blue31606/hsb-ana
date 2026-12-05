# `cam`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › [`cam`](cam.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](cam-logic.svg)](cam-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_data`、`i_del`、`i_key`、`i_wr` |
| → | `其他（輸出埠）` | `o_data`、`o_data_val` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv)）：

```systemverilog
L54   always_comb begin
L55     match_val = 0;
L56     match_idx = 0;
L57     for (i=0;i<DEPTH;i=i+1) begin
L58       if (ram[i][VALID_IDX] && (ram[i][0+:W_KEY] == i_key )) begin
L59         match_val = 1;
L60         match_idx = i;
L61       end
L62     end
L63   end

L65   assign o_data = ram[match_idx_reg][W_KEY+:W_DATA];

L66   assign o_data_val = match_val_reg;

L79   always_ff @(posedge i_clk) begin
L80   if (i_rst) begin
L81     match_val_reg     <= 0;
L82     match_idx_reg     <= 0;
L83     empty_val_reg     <= 0;
L84     empty_idx_reg     <= 0;
L85     wr_reg            <= 0;
L86     data_reg          <= 0;
L87     key_reg           <= 0;
L88   end
L89   else begin
L90     match_val_reg     <= match_val;
L91     match_idx_reg     <= match_idx;
L92     empty_val_reg     <= empty_val;
L93     empty_idx_reg     <= empty_idx;
L94     wr_reg            <= i_wr;
L95     data_reg          <= i_data;
L96     key_reg           <= i_key;
L97   end
L98   end

L100  always_ff @(posedge i_clk) begin
L101  if (i_rst) begin
L102    ram <= '{default:0};
L103  end
L104  else begin
L105    if (wr_reg && empty_val && !match_val_reg) begin
L106      ram[empty_idx] <= {1'b1,data_reg,key_reg};
L107    end
L108    else if (i_del && match_val_reg) begin
L109      ram[match_idx_reg] <= '0;
L110    end
L111  end
L112  end
```

行號連結：[L54](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L54-L63)、[L65](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L65-L65)、[L66](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L66-L66)、[L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L79-L98)、[L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L100-L112)
