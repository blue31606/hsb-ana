# `ptp_timer`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`ptp_timer`](ptp_timer.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`ptp_timer`](ptp_timer.md)。

## 概要

PTP 本地時鐘：`{sec, nano_sec}`，奈秒帶 `W_FRAC_NS` 位小數。每拍加上增量 `inc`（標稱值加 DPLL 的頻率調整 `i_fa_adj`），所以頻率可以微調。為了時序，提前一拍算好「加兩次增量」的 `nano_sec_2inc_r`，並比較是否超過 10^9（`nano_sec_gt_bil`）：超過時秒數加一、奈秒減 10^9（小數保留），同時輸出一拍 `o_pps`。`i_sync_ts_vld` 時直接把時間設成 `i_sync_ts`（粗同步：秒與奈秒，小數清 0）。`o_dly_asymm_ns` 是累積的非對稱延遲修正取整數奈秒部分。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_fa_adj`、`i_fa_adj_vld`、`i_sync_ts`、`i_sync_ts_vld` |
| → | `其他（輸出埠）` | `o_dly_asymm_ns`、`o_frac_nano_sec`、`o_inc`、`o_nano_sec`、`o_pps`、`o_sec` |

### 原始碼

**宣告**

```systemverilog
L64   logic signed [W_INC:0] inc;
L66   logic                  pps;
L67   logic           [31:0] sec;
L68   logic           [31:0] sec_inc;
L72   logic signed [W_FA-1:0] fa_adj;
L73   logic                   fa_adj_vld;
L127  logic [W_INC     + W_DLY_ASYMM_PTP:0] dly_asymm_ptp;
L128  logic [W_HIF_INC + W_DLY_ASYMM_HIF:0] dly_asymm_hif;
L129  logic [W_INC_TOT:0]                   dly_asymm_tot;
L141  logic [W_NS-1:0] nano_sec; //nano seconds incl frac nanosec
L142  logic [W_NS-1:0] nano_sec_inc;
L143  logic [W_NS-1:0] nano_sec_2inc;
L144  logic [W_NS-1:0] nano_sec_2inc_r;
L150  logic nano_sec_gt_bil;
L151  logic nano_sec_gt_bil_msb;
L152  logic nano_sec_gt_bil_lsb;
L153  logic sync_ts_vld_ff;
L158  logic [29:0] nano_sec_sub_bil;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv)）

```systemverilog
L70   assign sec_inc = sec + 1'b1;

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

L86   always_ff @(posedge i_pclk) begin
L87     if (i_prst) begin
L88       inc     <= {1'b0, default_inc[W_INC-1:0]};
L89     end
L90     else begin
L91       if (fa_adj_vld) begin
L92         inc <= signed'({1'b0, default_inc[W_INC-1:0]}) + signed'(fa_adj);
L93       end
L94     end
L95   end

L131  assign dly_asymm_ptp  = NUM_CLK_DLY_ASYMM_PTP * default_inc[W_INC-1:0];

L132  assign dly_asymm_hif  = NUM_CLK_DLY_ASYMM_HIF * default_hif_inc[W_HIF_INC-1:0];

L133  assign dly_asymm_tot  = dly_asymm_ptp + dly_asymm_hif;

L135  assign o_dly_asymm_ns = { {W_DLY-(W_INC_TOT-W_FRAC_NS){1'b0}}, dly_asymm_tot[W_INC_TOT:W_FRAC_NS]};

L146  assign nano_sec_inc [W_NS-1:0] = nano_sec[W_NS-1:0] + unsigned'(inc[W_INC-1:0]); //Next Clock value

L147  assign nano_sec_2inc[W_NS-1:1] = nano_sec[W_NS-1:1] + unsigned'(inc[W_INC-1:0]); //Next Next Clock value

L148  assign nano_sec_2inc[0]        = nano_sec[0];

L155  assign nano_sec_gt_bil_lsb = (nano_sec_2inc_r[W_FRAC_NS+W_GT_BIL_COMP-1:W_FRAC_NS+8] >= BILLION[W_GT_BIL_COMP-1:8]) ? 1'b1 : 1'b0;

L156  assign nano_sec_gt_bil     = nano_sec_gt_bil_msb && nano_sec_gt_bil_lsb && !sync_ts_vld_ff;

L159  assign nano_sec_sub_bil = nano_sec_2inc_r[W_NS-2:W_FRAC_NS] - BILLION[29:0];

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

行號連結：[L70](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L70-L70)、[L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L75-L84)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L86-L95)、[L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L131-L131)、[L132](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L132-L132)、[L133](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L133-L133)、[L135](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L135-L135)、[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L146-L146)、[L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L147-L147)、[L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L148-L148)、[L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L155-L155)、[L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L156-L156)、[L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L159-L159)、[L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L161-L198)、[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L200-L200)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L201-L201)、[L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L202-L202)、[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L203-L203)、[L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_timer.sv#L204-L204)

</details>
