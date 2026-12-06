# `ptp_calc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`ptp_calc`](ptp_calc.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`ptp_calc`](ptp_calc.md)。

## 概要

PTP 的 offset 與路徑延遲計算，兩個獨立的狀態機。共同前處理：`dly_asymm` = 設定的非對稱延遲 + IP 內部非對稱；`sync_cf` = Sync 與 Follow_Up 的 correctionField 相加；`dly_cf` 同理。每個時間戳 `{sec, ns}` 都先換算成以奈秒為單位的定點數（`*_TS*_MULTI` 狀態用多拍乘法器，等 `sync_timer_done` / `dly_timer_done`）。Sync 路徑：`i_sync_ld` 時取 t1（master 送出）、t2（本地收到），算 `t1 − t2`，加上 correctionField 得 `ofm_no_dly`，再加非對稱修正，最後加上平均路徑延遲 `mean_dly_avg`，輸出 offset `o_ofm`（給 DPLL 當相位誤差）。Delay 路徑：E2E 模式下 t1/t2 是 Delay_Req 的兩端時間，差值加 CF 成 `dly_sm`，另一半直接用 Sync 路徑的 `ofm_no_dly`；P2P 模式另外取 t3/t4 算 `dly_ms`。兩者相加取絕對值再除以 2 成 `mean_dly`，送 `u_moving_avg` 平滑後回到 offset 計算。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_P2P`、`i_cfg_dly_asymm`、`i_dly_cf_ns`、`i_dly_follow_up_cf_ns`、`i_dly_ld`、`i_dly_t1_ts`、`i_dly_t2_ts`、`i_dly_t3_ts`、`i_dly_t4_ts`、`i_follow_up_cf_ns` …（共 15） |
| → | `u_moving_avg` | `mean_dly`、`mean_dly_vld` |
| → | `其他（輸出埠）` | `o_ofm`、`o_ofm_vld` |

### 原始碼

**宣告**

```systemverilog
L78   logic [2:0] sync_timer;
L79   logic       sync_timer_done;
L82   logic [2:0] dly_timer;
L83   logic       dly_timer_done;
L86   logic [79:0] sync_ts;
L87   logic [79:0] sync_ts_r;
L88   logic [79:0] dly_ts;
L89   logic [79:0] dly_ts_r;
L103  logic [63:0] sync_mult;
L104  logic [63:0] dly_mult;
L105  logic [63:0] sync_mult_ts_f;
L106  logic [63:0] dly_mult_ts_f;
L123  logic          [63:0] sync_ts_add;
L124  logic          [63:0] dly_ts_add;
L126  logic unsigned [63:0] sync_ts_fp;
L127  logic unsigned [63:0] dly_ts_fp;
L144  logic        [63:0]      sync_ts1_fp;
L145  logic        [63:0]      sync_ts2_fp;
L146  logic        [W_DLY-1:0] sync_cf;
L147  logic        [W_DLY-1:0] dly_cf;
L148  logic signed [W_OFM-1:0] sync_diff;
L149  logic signed [W_OFM-1:0] corr_sync;
L150  logic signed [W_OFM-1:0] ofm_no_dly;
L151  logic signed [W_OFM-1:0] ofm;
L152  logic                    ofm_vld;
L154  logic        [63:0]      dly_ts1_fp;
L155  logic        [63:0]      dly_ts2_fp;
L156  logic        [63:0]      dly_ts3_fp;
L157  logic        [63:0]      dly_ts4_fp;
L158  logic        [W_DLY-1:0] mean_dly;
L159  logic                    mean_dly_vld;
L160  logic        [W_DLY-1:0] mean_dly_avg;
L161  logic                    mean_dly_avg_vld;
L163  logic signed [W_OFM-1:0] dly_sm;
L164  logic signed [W_OFM-1:0] dly_ms;
L165  logic signed [W_OFM-1:0] dly_diff;
L166  logic signed [W_DLY-1:0] dly;
L167  logic        [W_DLY-1:0] dly_asymm;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv)）

```systemverilog
L80   assign sync_timer_done = sync_timer[2];

L84   assign dly_timer_done = dly_timer[2];

L92   always_ff @(posedge i_pclk) begin
L93     if (i_prst) begin
L94       sync_ts_r <= 0;
L95       dly_ts_r  <= 0;
L96     end
L97     else begin
L98       sync_ts_r <= sync_ts;
L99       dly_ts_r  <= dly_ts;
L100    end
L101  end

L108  assign sync_mult = sync_ts_r[63:32] * BILLION;

L109  assign dly_mult  = dly_ts_r[63:32]  * BILLION;

L112  always_ff @(posedge i_pclk) begin
L113    if (i_prst) begin
L114      sync_mult_ts_f  <= 0;
L115      dly_mult_ts_f   <= 0;
L116    end
L117    else begin
L118      sync_mult_ts_f  <= sync_mult;
L119      dly_mult_ts_f   <= dly_mult;
L120    end
L121  end

L129  assign sync_ts_add = sync_mult_ts_f + sync_ts_r[29:0];

L130  assign dly_ts_add  = dly_mult_ts_f  + dly_ts_r[29:0];

L133  always_ff @(posedge i_pclk) begin
L134    if (i_prst) begin
L135      sync_ts_fp <= 0;
L136      dly_ts_fp  <= 0;
L137    end
L138    else begin
L139      sync_ts_fp <= sync_ts_add;
L140      dly_ts_fp  <= dly_ts_add;
L141    end
L142  end

L169  always_ff @(posedge i_pclk) begin
L170    if (i_prst) begin
L171      dly_asymm <= '0;
L172      sync_cf <= '0;
L173      dly_cf <= '0;
L174    end
L175    else begin
L176      dly_asymm <= i_cfg_dly_asymm[W_DLY-1:0] + i_ip_dly_asymm[W_DLY-1:0];
L177      sync_cf <= i_sync_cf_ns[W_DLY-1:0] + i_follow_up_cf_ns[W_DLY-1:0];
L178      dly_cf <= i_dly_cf_ns[W_DLY-1:0] + i_dly_follow_up_cf_ns[W_DLY-1:0];
L179    end
L180  end

L181  always_ff @(posedge i_pclk) begin
L182    if (i_prst) begin
L183      sync_timer   <= 1'b0;
L184      sync_ts      <= '0;
L185      sync_ts1_fp  <= '0;
L186      sync_ts2_fp  <= '0;
L187      sync_diff    <= '0;
L188      corr_sync    <= '0;
L189      ofm_no_dly   <= '0;
L190      ofm          <= '0;
L191      ofm_vld      <= 1'b0;
L192      sync_state   <= SYNC_IDLE;
L193    end
L194    else begin
L195      case (sync_state)
L196      SYNC_IDLE: begin
L197        ofm_vld      <= 1'b0;
L198        if (i_sync_ld) begin
L199          sync_ts    <= i_sync_t1_ts;
L200          sync_state <= SYNC_TS1_MULTI;
L201        end
L202      end
L203      SYNC_TS1_MULTI: begin
L204        sync_timer <= sync_timer + 1'b1;
L205        if (sync_timer_done) begin
L206          sync_timer  <= 0;
L207          sync_ts1_fp <= sync_ts_fp;
L208          sync_ts     <= i_sync_t2_ts;
L209          sync_state  <= SYNC_TS2_MULTI;
L210        end
L211      end
L212        SYNC_TS2_MULTI: begin
L213        sync_timer <= sync_timer + 1'b1;
L214        if (sync_timer_done) begin
L215          sync_timer  <= 0;
L216          sync_ts2_fp <= sync_ts_fp;
L217          sync_state  <= SYNC_SUB;
L218        end
L219      end
L220      SYNC_SUB: begin
L221        sync_diff    <= sync_ts1_fp[W_OFM-1:0] - sync_ts2_fp[W_OFM-1:0];
L222        sync_state   <= SYNC_CF_ADD;
L223      end
L224      SYNC_CF_ADD: begin
L225        ofm_no_dly  <= signed'(sync_diff) + signed'({1'b0,sync_cf[W_DLY-1:0]});
L226        sync_state  <= SYNC_CORR;
L227      end
L228      SYNC_CORR: begin
L229        corr_sync   <= signed'(ofm_no_dly) + signed'({1'b0,dly_asymm[W_DLY-1:0]});
L230        sync_state  <= SYNC_ADD_DLY;
L231      end
L232      SYNC_ADD_DLY: begin
L233        ofm         <= signed'(corr_sync) + signed'(mean_dly_avg);
L234        ofm_vld     <= 1'b1;
L235        sync_state  <= SYNC_IDLE;
L236      end
L237      endcase
L238    end
L239  end

L241  always_ff @(posedge i_pclk) begin
L242    if (i_prst) begin
L243      dly_timer    <= 1'b0;
L244      dly_ts       <= '0;
L245      dly_ts1_fp   <= '0;
L246      dly_ts2_fp   <= '0;
L247      dly_ts3_fp   <= '0;
L248      dly_ts4_fp   <= '0;
L249      dly_diff     <= '0;
L250      dly_sm       <= '0;
L251      dly_ms       <= '0;
L252      dly          <= '0;
L253      mean_dly     <= '0;
L254      mean_dly_vld <= 1'b0;
L255      dly_state    <= DLY_IDLE;
L256    end
L257    else begin
L258      case (dly_state)
L259        DLY_IDLE: begin
L260          mean_dly_vld <= 1'b0;
L261          dly_ms       <= ofm_no_dly;
L262          if (i_dly_ld) begin
L263            dly_ts    <= i_dly_t1_ts;
L264            dly_state <= DLY_TS1_MULTI;
L265          end
L266        end
L267        DLY_TS1_MULTI: begin
L268          dly_timer <= dly_timer + 1'b1;;
L269          if (dly_timer_done) begin
L270            dly_timer  <= 0;
L271            dly_ts     <= i_dly_t2_ts;
L272            dly_ts1_fp <= dly_ts_fp;
L273            dly_state  <= DLY_TS2_MULTI;
L274          end
L275        end
L276        DLY_TS2_MULTI: begin
L277          dly_timer <= dly_timer + 1'b1;;
L278          if (dly_timer_done) begin
L279            dly_timer  <= 0;
L280            dly_ts2_fp <= dly_ts_fp;
L281            dly_state  <= DLY_SUB_SM;
L282          end
L283        end
L284        DLY_SUB_SM: begin
L285          dly_diff  <= dly_ts1_fp[W_OFM-1:0] - dly_ts2_fp[W_OFM-1:0];
L286          dly_state <= DLY_CF_SM;
L287        end
L288        DLY_CF_SM: begin
L289          dly_sm    <= signed'(dly_diff) + signed'({1'b0,dly_cf[W_DLY-1:0]});
L290          if (i_P2P) begin
L291            dly_ts    <= i_dly_t3_ts;
L292            dly_state <= DLY_TS3_MULTI;
L293          end
L294          else begin
L295            dly_state <= DLY_ADD_SM_MS;
L296          end
L297        end
L298        DLY_TS3_MULTI: begin
L299          dly_timer <= dly_timer + 1'b1;;
L300          if (dly_timer_done) begin
L301            dly_timer  <= 0;
L302            dly_ts     <= i_dly_t4_ts;
L303            dly_ts3_fp <= dly_ts_fp;
L304            dly_state  <= DLY_TS4_MULTI;
L305          end
L306        end
L307        DLY_TS4_MULTI: begin
L308          dly_timer <= dly_timer + 1'b1;;
L309          if (dly_timer_done) begin
L310            dly_timer  <= 0;
L311            dly_ts4_fp <= dly_ts_fp;
L312            dly_state  <= DLY_SUB_MS;
L313          end
L314        end
L315        DLY_SUB_MS: begin
L316          dly_ms    <= dly_ts3_fp[W_OFM-1:0] - dly_ts4_fp[W_OFM-1:0];
L317          dly_state <= DLY_ADD_SM_MS;
L318        end
L319        DLY_ADD_SM_MS: begin
L320          dly       <= signed'(dly_sm) + signed'(dly_ms);
L321          dly_state <= DLY_ABS;
L322        end
L323        DLY_ABS: begin
L324          if (dly[W_DLY-1]) begin
L325            dly <= -signed'(dly);
L326          end
L327          dly_state <= DLY_MEAN;
L328        end
L329        DLY_MEAN: begin
L330          mean_dly     <= dly >> 1;
L331          mean_dly_vld <= 1'b1;
L332          dly_state    <= DLY_IDLE;
L333        end
L334      endcase
L335    end
L336  end

L351  assign o_mean_dly     = mean_dly_avg;

L352  assign o_mean_dly_vld = mean_dly_avg_vld;

L354  assign o_ofm          = ofm;

L355  assign o_ofm_vld      = ofm_vld;
```

行號連結：[L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L80-L80)、[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L84-L84)、[L92](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L92-L101)、[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L108-L108)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L109-L109)、[L112](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L112-L121)、[L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L129-L129)、[L130](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L130-L130)、[L133](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L133-L142)、[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L169-L180)、[L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L181-L239)、[L241](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L241-L336)、[L351](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L351-L351)、[L352](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L352-L352)、[L354](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L354-L354)、[L355](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L355-L355)

</details>
