# `axis_arb`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](axis_arb-logic.svg)](axis_arb-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `axis_arb` | `pkt_active` |
| → | `axis_arb` | `pkt_active` |

## 宣告

```systemverilog
L95   logic                    pkt_active;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv)）：

```systemverilog
L98   always_ff @(posedge i_clk) begin
L99     if (i_rst) begin
L100      pkt_active                  <= 1'b0;
L101    end
L102    else begin
L103      if (r_axis_tvalid[gnt_idx]) begin
L104        if (r_axis_tlast[gnt_idx]) begin
L105          pkt_active              <= 1'b0;
L106        end
L107        else begin
L108          pkt_active              <= 1'b1;
L109        end
L110      end
L111    end
L112  end
```

行號連結：[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L98-L112)
