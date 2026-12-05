# `ptp_top`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](ptp_top-logic.svg)](ptp_top-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_ptp_calc` | `mean_dly_vld` |
| → | `u_ptp_calc` | `first_dly_rx_dpll_en`、`first_sync_rx_dpll_en` |
| → | `u_ptp_timer` | `latch_sync` |
| → | `其他（輸出埠）` | `o_ptp_en_sync_rx` |

## 宣告

```systemverilog
L118  logic        first_sync_rx_dpll_en;
L120  logic        first_dly_rx_dpll_en;
L125  logic               mean_dly_vld;
L219  logic       latch_sync;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv)）：

```systemverilog
L186  assign stat_reg[ptp_sync_stat - stat_ofst] = {28'd0,first_dly_rx_dpll_en,first_sync_rx_dpll_en,first_dly_rx &&!pps_det[2],first_sync_rx};

L226  always_ff @(posedge i_pclk) begin
L227    if (i_prst) begin
L228      pps_det               <= 'd0;
L229      first_sync_rx         <= 1'b0;
L230      first_dly_rx          <= 1'b0;
L231      first_sync_rx_dpll_en <= 1'b0;
L232      first_dly_rx_dpll_en  <= 1'b0;
L233      latch_sync            <= 1'b0;
L234      latch_dly             <= 1'b0;
L235      dpll_en_ff            <= 1'b0;
L236    end
L237    else begin
L238      dpll_en_ff <= dpll_en;
L239  
L240      latch_sync            <= sync_ld && latch_sync   ? 1'b0 :
L241                                pps_det[2] && dpll_en   ? 1'b1 :
L242                                dpll_en_posedge         ? 1'b1 :
L243                                !dpll_en                ? 1'b0 :
L244                                latch_sync;
L245  
L246      latch_dly             <= dly_ld && latch_dly     ? 1'b0 :
L247                                pps_det[2] && dpll_en   ? 1'b1 :
L248                                dpll_en_posedge         ? 1'b1 :
L249                                !dpll_en                ? 1'b0 :
L250                                latch_dly;
L251  
L252      first_sync_rx         <= sync_ld                 ? 1'b1 :
L253                                pps_det[2]              ? 1'b0 :
L254                                first_sync_rx;
L255  
L256      first_dly_rx          <= dly_ld                  ? 1'b1 :
L257                                pps_det[2]              ? 1'b0 :
L258                                first_dly_rx;
L259  
L260      first_sync_rx_dpll_en <= sync_ld && latch_sync   ? 1'b1 :
L261                                pps_det[2] || !dpll_en  ? 1'b0 :
L262                                first_sync_rx_dpll_en;
L263  
L264      first_dly_rx_dpll_en  <= dly_ld && latch_dly     ? 1'b1 :
L265                                pps_det[2] || !dpll_en  ? 1'b0 :
L266                                first_dly_rx_dpll_en;
L267  
L268      //If SYNC msg is not received in 3 consec PPS, need to re-latch
L269      pps_det <= sync_ld  ? 'd0                  :
L270                  pps      ? {pps_det[1:0], 1'b1} :
L271                  pps_det;
L272    end
L273  end

L286  assign o_ptp_en_sync_rx = first_sync_rx_dpll_en;
```

行號連結：[L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L186-L186)、[L226](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L226-L273)、[L286](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L286-L286)
