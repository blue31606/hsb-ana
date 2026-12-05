# `ptp_timer`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`ptp_timer`](ptp_timer.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](ptp_timer-logic.svg)](ptp_timer-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_fa_adj`、`i_fa_adj_vld`、`i_sync_ts`、`i_sync_ts_vld` |
| → | `其他（輸出埠）` | `o_dly_asymm_ns`、`o_frac_nano_sec`、`o_inc`、`o_nano_sec`、`o_pps`、`o_sec` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv)）：

```systemverilog
L75   always_ff @(posedge i_pclk) begin
L76     if (i_prst) begin
L77       fa_adj     <= 0;
L78       fa_adj_vld <= 0;
L79     end
L80     else begin
L81       fa_adj     <= i_fa_adj;
L82       fa_adj_vld <= i_fa_adj_vld;
L83     end
L84   end

L135  assign o_dly_asymm_ns = { {W_DLY-(W_INC_TOT-W_FRAC_NS){1'b0}}, dly_asymm_tot[W_INC_TOT:W_FRAC_NS]};

L161  always_ff @(posedge i_pclk) begin
L162    if (i_prst) begin
L163      pps                 <= 1'b0;
L164      sec                 <= 0;
L165      nano_sec            <= 0;
L166      nano_sec_2inc_r     <= 0;
L167      nano_sec_gt_bil_msb <= 1'b0;
L168      sync_ts_vld_ff      <= 1'b0;
L169    end
L170    else begin
L171      pps   <= nano_sec_gt_bil ? 1'b1 :
L172                                  1'b0;
L173  
L174      sec   <= i_sync_ts_vld   ? i_sync_ts[79:32] :
L175                nano_sec_gt_bil ? sec_inc          :
L176                                  sec;
L177  
L178      sync_ts_vld_ff      <= i_sync_ts_vld;
L179  
L180      nano_sec_gt_bil_msb <= (nano_sec_2inc_r[W_NS-1:W_FRAC_NS+W_GT_BIL_COMP] >= BILLION[30:W_GT_BIL_COMP]) ? 1'b1 : 1'b0;
L181  
L182      nano_sec[W_NS     -1:W_FRAC_NS]        <= i_sync_ts_vld   ? i_sync_ts[31:0]  :
L183                                                nano_sec_gt_bil ? nano_sec_sub_bil :
L184                                                                  nano_sec_inc[W_NS-1:W_FRAC_NS];
L185  
L186      nano_sec[W_FRAC_NS-1:        0]        <= i_sync_ts_vld   ? 0                              :
L187                                                nano_sec_gt_bil ? nano_sec_2inc_r[W_FRAC_NS-1:0] :
L188                                                                  nano_sec_inc[W_FRAC_NS-1:0];
L189  
L190      nano_sec_2inc_r[W_NS     -1:W_FRAC_NS] <= i_sync_ts_vld   ? i_sync_ts[31:0] + unsigned'(inc[W_INC-1:W_FRAC_NS]) :
L191                                                nano_sec_gt_bil ? 0                                                   :
L192                                                                  nano_sec_2inc[W_NS-1:W_FRAC_NS];
L193  
L194      nano_sec_2inc_r[W_FRAC_NS-1:        0] <= i_sync_ts_vld   ? unsigned'(inc[W_FRAC_NS-1:0])  :
L195                                                nano_sec_gt_bil ? 0                              :
L196                                                                  nano_sec_2inc[W_FRAC_NS-1:0];
L197    end
L198  end

L200  assign o_pps           = pps;

L201  assign o_sec           = {16'd0, sec};

L202  assign o_nano_sec      = {2'h0, nano_sec[W_NS-1:W_FRAC_NS]};

L203  assign o_frac_nano_sec = nano_sec[W_FRAC_NS-1:0];

L204  assign o_inc           = inc;
```

行號連結：[L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L75-L84)、[L135](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L135-L135)、[L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L161-L198)、[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L200-L200)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L201-L201)、[L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L202-L202)、[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L203-L203)、[L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L204-L204)
