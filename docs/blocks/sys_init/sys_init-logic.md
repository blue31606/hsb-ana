# `sys_init`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`sys_init`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](sys_init-logic.svg)](sys_init-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_init` |
| ← | `u_reg_init` | `init_done`、`init_err` |
| → | `u_reg_init` | `init_en` |
| → | `其他（輸出埠）` | `o_done` |

## 宣告

```systemverilog
L42   logic       init_en;
L68   logic              init_err;
L69   logic              init_done;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv)）：

```systemverilog
L44   always_ff @(posedge i_aclk) begin
L45     if (i_arst) begin
L46       init_q     <= 1'b0;
L47       init_en    <= 1'b0;
L48     end
L49     else begin
L50       init_q     <= i_init;
L51       if (!init_en) begin
L52         init_en    <= i_init & !init_q;
L53       end
L54     end
L55   end

L96   always_ff @(posedge i_aclk) begin
L97     if (i_arst) begin
L98       done <= 0;
L99     end
L100    else begin
L101      done <= done | init_done;
L102    end
L103  end

L105  assign o_done = done;
```

行號連結：[L44](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L44-L55)、[L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L96-L103)、[L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L105-L105)
