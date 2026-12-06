# `ptp_top`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`ptp_top`](README.md)。

## 概要

PTP 鎖定流程的控制旗標。`pps_det` 是一個 3 位移位暫存器：每個 PPS 移入 1，收到 Sync（`sync_ld`）就清 0——連續 3 個 PPS 都沒收到 Sync（`pps_det[2]`）視為失鎖。`latch_sync` / `latch_dly` 在 DPLL 致能的上升沿或失鎖時拉起，表示「下一個 Sync / Delay 結果要拿來重新粗同步」；用掉後清 0。`first_sync_rx` / `first_dly_rx` 記錄是否收到過 Sync / Delay 結果，`*_dpll_en` 版本表示 DPLL 致能後是否已完成第一次，失鎖或關閉 DPLL 時清除。`first_sync_rx_dpll_en` 輸出成 `o_ptp_en_sync_rx`，這四個旗標也放在狀態暫存器 `ptp_sync_stat` 供軟體查詢。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_ptp_calc` | `mean_dly_vld` |
| → | `u_ptp_calc` | `first_dly_rx_dpll_en`、`first_sync_rx_dpll_en` |
| → | `u_ptp_timer` | `latch_sync` |
| → | `其他（輸出埠）` | `o_ptp_en_sync_rx` |

### 原始碼

**宣告**

```systemverilog
L74   logic                  ptp_rx_vld;
L75   logic [           7:0] ptp_rx_data [PTP_INGRESS_WIDTH/8];
L76   logic [    W_USER-1:0] ptp_rx_axis_tuser;
L78   logic [2:0] pps_det;
L81   logic        sync_msg_vld;
L82   logic        follow_up_msg_vld;
L83   logic        dly_resp_msg_vld;
L84   logic        pdly_req_msg_vld;
L85   logic        pdly_resp_msg_vld;
L86   logic        pdly_resp_follow_up_msg_vld;
L88   logic [15:0] flag;
L89   logic        two_step;
L91   logic [47:0] cf_ns;
L92   logic [63:0] src_clkid;
L93   logic [15:0] src_portid;
L94   logic [15:0] seq_id;
L95   logic [79:0] timestamp;
L96   logic [63:0] req_src_portidentity;
L97   logic [15:0] req_src_portid;
L100  logic        dly_req;
L101  logic [79:0] sync_t1_ts;
L102  logic [79:0] sync_t2_ts;
L103  logic [47:0] sync_cf_ns;
L104  logic [47:0] follow_up_cf_ns;
L105  logic        sync_ld;
L108  logic [79:0] dly_t1_ts;
L109  logic [79:0] dly_t2_ts;
L110  logic [79:0] dly_t3_ts;
L111  logic [79:0] dly_t4_ts;
L112  logic [47:0] dly_cf_ns;
L113  logic [47:0] dly_follow_up_cf_ns;
L114  logic        dly_ld;
L117  logic        first_sync_rx;
L118  logic        first_sync_rx_dpll_en;
L119  logic        first_dly_rx;
L120  logic        first_dly_rx_dpll_en;
L122  logic signed [31:0] ofm;
L123  logic               ofm_vld;
L124  logic signed [31:0] mean_dly;
L125  logic               mean_dly_vld;
L128  logic        pps;
L129  logic [47:0] sec;
L130  logic [31:0] nano_sec;
L131  logic [47:0] inc;
L134  logic [31:0] fa_adj;
L135  logic        fa_adj_vld;
L138  logic [PTP_EGRESS_WIDTH-1:0]           ptp_tx_data;
L139  logic                                  ptp_tx_vld;
L140  logic [$clog2(PTP_EGRESS_WIDTH/8+1)-1:0] ptp_tx_len;
L143  logic [W_DLY-1:0] ip_dly_asymm;
L148  logic [31:0] ctrl_reg [ptp_nctrl];
L149  logic [31:0] stat_reg [ptp_nstat];
L151  logic        dpll_cfg1_en;
L152  logic        dpll_cfg2_en;
L153  logic        dpll_en;
L154  logic [31:0] dpll_cfg1;
L155  logic [31:0] dpll_cfg2;
L156  logic [31:0] dly_asymm;
L157  logic [ 1:0] avg_fact;
L158  logic [ 1:0] ptp_profile;
L159  logic        is_gPTP;
L160  logic        is_gPTP_sync;
L161  logic        is_1588_e2e;
L162  logic        is_1588_p2p;
L163  logic [ 7:0] ptp_domain;
L164  logic [ 2:0] ptp_pcp;
L165  logic [ 2:0] ptp_pcp_sync;
L219  logic       latch_sync;
L220  logic       latch_dly;
L221  logic       dpll_en_ff;
L222  logic       dpll_en_posedge;
L275  logic tx_ts_vld_sync;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv)）

```systemverilog
L90   assign       two_step = flag[9];

L168  assign dpll_cfg1_en    = ctrl_reg[ptp_ctrl][0];

L169  assign dpll_cfg2_en    = ctrl_reg[ptp_ctrl][1];

L170  assign dpll_en         = dpll_cfg1_en || dpll_cfg2_en;

L171  assign dly_asymm       = ctrl_reg[ptp_ctrl_dly];

L172  assign dpll_cfg1       = ctrl_reg[ptp_ctrl_dpll_cfg1];

L173  assign dpll_cfg2       = ctrl_reg[ptp_ctrl_dpll_cfg2];

L174  assign avg_fact        = ctrl_reg[ptp_ctrl_avg_fact][1:0];

L175  assign ptp_profile     = ctrl_reg[ptp_ctrl_profile][1:0];

L176  assign ptp_domain      = ctrl_reg[ptp_ctrl_domain][7:0];

L177  assign ptp_pcp         = ctrl_reg[ptp_ctrl_pcp][2:0];

L179  assign is_1588_e2e = (ptp_profile == 2'h0) ? 1'b1 : 1'b0;

L180  assign is_1588_p2p = (ptp_profile == 2'h2) ? 1'b1 : 1'b0;

L181  assign is_gPTP     = (ptp_profile == 2'h1) ? 1'b1 : 1'b0;

L184  assign stat_reg[ptp_sync_ts_0 - stat_ofst] = sync_t1_ts[31:0];

L185  assign stat_reg[ptp_sync_cf_0 - stat_ofst] = sync_cf_ns[31:0];

L186  assign stat_reg[ptp_sync_stat - stat_ofst] = {28'd0,first_dly_rx_dpll_en,first_sync_rx_dpll_en,first_dly_rx &&!pps_det[2],first_sync_rx};

L187  assign stat_reg[ptp_ofm       - stat_ofst] = { {32-W_OFM{ofm[W_OFM-1]}}, ofm[W_OFM-1:0]};

L188  assign stat_reg[ptp_mean_dly  - stat_ofst] = { {32-W_DLY{mean_dly[W_DLY-1]}}, mean_dly[W_DLY-1:0]};

L189  assign stat_reg[ptp_inc       - stat_ofst] = inc[31:0];

L190  assign stat_reg[ptp_fa_adj    - stat_ofst] = { {32-W_FA{fa_adj[W_FA-1]}}, fa_adj[W_FA-1:0]};

L191  assign stat_reg[ptp_dly_cf_0  - stat_ofst] = dly_cf_ns[31:0];

L192  assign stat_reg[ptp_ip_dly_asymm - stat_ofst] = ip_dly_asymm;

L224  assign dpll_en_posedge = dpll_en && !dpll_en_ff;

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

L510  assign o_pps      = pps;

L511  assign o_sec      = sec;

L512  assign o_nano_sec = nano_sec;
```

行號連結：[L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L90-L90)、[L168](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L168-L168)、[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L169-L169)、[L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L170-L170)、[L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L171-L171)、[L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L172-L172)、[L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L173-L173)、[L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L174-L174)、[L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L175-L175)、[L176](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L176-L176)、[L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L177-L177)、[L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L179-L179)、[L180](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L180-L180)、[L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L181-L181)、[L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L184-L184)、[L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L185-L185)、[L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L186-L186)、[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L187-L187)、[L188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L188-L188)、[L189](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L189-L189)、[L190](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L190-L190)、[L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L191-L191)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L192-L192)、[L224](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L224-L224)、[L226](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L226-L273)、[L286](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L286-L286)、[L510](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L510-L510)、[L511](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L511-L511)、[L512](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L512-L512)

</details>
