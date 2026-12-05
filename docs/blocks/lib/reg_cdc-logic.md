# `reg_cdc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › [`reg_cdc`](reg_cdc.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](reg_cdc-logic.svg)](reg_cdc-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_a_reg`、`i_a_val` |
| → | `其他（輸出埠）` | `o_b_reg`、`o_b_val` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv)）：

```systemverilog
L43   always_ff @(posedge i_a_clk) begin
L44     if (i_a_rst) begin
L45       a_val_q      <= '0;
L46       a_val_qq     <= '0;
L47       b2a_ack_sync <= '0;
L48       a_reg_q      <= '0;
L49       a_reg_qq     <= '0;
L50     end
L51     else begin
L52       a_val_q      <= i_a_val;
L53       a_val_qq     <= (a_val_q | a_val_qq) & ~b2a_ack_sync[1];
L54       b2a_ack_sync <= {b2a_ack_sync[0], b2a_ack};
L55       if (i_a_val) begin
L56         a_reg_q      <= i_a_reg;
L57       end
L58       if (a_val_q && !a_val_qq) begin
L59         a_reg_qq   <= a_reg_q;
L60       end
L61     end
L62   end

L86   assign o_b_val = a2b_val_sync[2];

L87   assign o_b_reg = a2b_reg_sync;
```

行號連結：[L43](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv#L43-L62)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv#L86-L86)、[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv#L87-L87)
