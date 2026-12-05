# `reset_sync`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`reset_gen`](../reset_gen/README.md) › [`reset_sync`](reset_sync.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](reset_sync-logic.svg)](reset_sync-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_arst_n`、`i_locked` |
| → | `其他（輸出埠）` | `o_arst_n` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv)）：

```systemverilog
L32   always_ff @(posedge i_clk or negedge i_arst_n) begin
L33     if (!i_arst_n) begin
L34       aasr_rst   <=  1;
L35       aasr_rst_q <=  1;
L36       arst       <=  1;
L37       arst_n     <=  0;
L38     end
L39     else begin
L40       aasr_rst   <=  i_srst | ~i_locked;
L41       aasr_rst_q <=  aasr_rst;
L42       arst       <=  aasr_rst_q;
L43       arst_n     <= ~aasr_rst_q;
L44     end
L45   end

L48   assign o_arst_n = arst_n;
```

行號連結：[L32](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv#L32-L45)、[L48](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv#L48-L48)
