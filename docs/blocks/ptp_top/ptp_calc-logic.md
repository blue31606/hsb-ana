# `ptp_calc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`ptp_calc`](ptp_calc.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](ptp_calc-logic.svg)](ptp_calc-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_P2P`、`i_cfg_dly_asymm`、`i_dly_cf_ns`、`i_dly_follow_up_cf_ns`、`i_dly_ld`、`i_dly_t1_ts`、`i_dly_t2_ts`、`i_dly_t3_ts`、`i_dly_t4_ts`、`i_follow_up_cf_ns` …（共 15） |
| → | `u_moving_avg` | `mean_dly`、`mean_dly_vld` |
| → | `其他（輸出埠）` | `o_ofm`、`o_ofm_vld` |

## 宣告

```systemverilog
L158  logic        [W_DLY-1:0] mean_dly;
L159  logic                    mean_dly_vld;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv)）：

```systemverilog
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
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L169-L180)、[L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L181-L239)、[L241](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_calc.sv#L241-L336)
