# `apb_switch`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`apb_intc_top`](apb_intc_top.md) › [`apb_switch`](apb_switch.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`apb_switch`](apb_switch.md)。

## 概要

APB 一對多（以及可選的多對一）交換。目標從端由位址高位決定：`apb_sidx = paddr[W_OFSET+W_SW-1:W_OFSET]`，超出 `N_SPORT` 時不選任何從端；送給從端的 `paddr` 只保留低 `W_OFSET` 位。有多個主端時由 `rrarb_inst` 輪流授權（`apb_midx`），單主端時固定為 0。暫存版本的狀態機：IDLE 看到授權的 `psel` 就鎖存位址與資料並選中從端 → REQUESTED 拉 `penable` 等 `pready`（或逾時 / 主端放棄）→ 清掉輸出 → DELAY 等 10 拍再回 IDLE（讓同一主端有時間排下一筆，維持仲裁）。回應方向把選中從端的 `pready` / `prdata` / `pserr` 送回；`i_apb_timeout` 時強制回 `pready`、`pserr` 與讀值 `0xBADADD12`。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `rrarb_inst` | `apb_midx`、`apb_midx_grant_onehot` |
| ← | `APB（輸入埠）` | `i_apb_m2s` |
| ← | `其他（輸入埠）` | `i_apb_timeout` |
| → | `rrarb_inst` | `IDLE`、`apb_midx_req_onehot`、`state` |
| → | `APB（輸出埠）` | `o_apb_m2s` |

### 原始碼

**宣告**

```systemverilog
L44   logic                 apb_pready;
L45   logic [W_MPORT - 1:0] apb_midx;
L46   logic [W_SPORT - 1:0] apb_sidx;
L47   logic                 apb_pserr;
L48   logic [         31:0] apb_prdata;
L77     logic               psel_active;
L78     logic [N_MPORT-1:0] apb_midx_req_onehot;
L79     logic [N_MPORT-1:0] apb_midx_grant_onehot;
L80     logic [3:0]         delay_cnt;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv)）

```systemverilog
L58     assign apb_midx = 0;

L60     always_comb begin
L61       o_apb_m2s = '{default:0};
L62       for (int j=0;j<N_SPORT;j++) begin
L63         o_apb_m2s[j].penable  = i_apb_m2s[apb_midx].penable;
L64         o_apb_m2s[j].pwrite   = i_apb_m2s[apb_midx].pwrite;
L65         o_apb_m2s[j].paddr    = i_apb_m2s[apb_midx].paddr[W_OFSET-1:0];
L66         o_apb_m2s[j].pwdata   = i_apb_m2s[apb_midx].pwdata;
L67       end
L68   
L69       o_apb_m2s[apb_sidx].psel = N_SPORT > i_apb_m2s[apb_midx].paddr[W_OFSET+W_SW-1:W_OFSET] ?
L70                                 i_apb_m2s[apb_midx].psel                                    :
L71                                 0;
L72     end

L83     always_comb begin
L84       apb_midx_req_onehot = '0;
L85       for (int i=0; i<N_MPORT; i++) begin
L86         if (i_apb_m2s[i].psel) begin
L87           apb_midx_req_onehot[i] = 1'b1;
L88         end
L89       end
L90     end

L104    assign psel_active = |apb_midx_grant_onehot;

L106    always @(posedge i_apb_clk) begin
L107      if (i_apb_reset) begin
L108        state      <= IDLE;
L109        state_prev <= IDLE;
L110        o_apb_m2s  <= '{default:0};
L111        delay_cnt  <= 0;
L112      end
L113      else begin
L114        state_prev <= state;
L115          case (state)
L116            IDLE: begin
L117            o_apb_m2s <= '{default:0};
L118            if (psel_active) begin
L119              state                    <= REQUESTED;
L120              o_apb_m2s[apb_sidx].psel <= N_SPORT > i_apb_m2s[apb_midx].paddr[W_OFSET+W_SW-1:W_OFSET] ?
L121                                          i_apb_m2s[apb_midx].psel                                    :
L122                                          0;
L123              for (int j=0;j<N_SPORT;j++) begin
L124                o_apb_m2s[j].pwrite   <= i_apb_m2s[apb_midx].pwrite;
L125                o_apb_m2s[j].paddr    <= i_apb_m2s[apb_midx].paddr[W_OFSET-1:0];
L126                o_apb_m2s[j].pwdata   <= i_apb_m2s[apb_midx].pwdata;
L127              end
L128            end
L129            delay_cnt  <= 0;
L130          end
L131          REQUESTED: begin
L132            if (i_apb_timeout || !i_apb_m2s[apb_midx].psel) begin
L133              o_apb_m2s[apb_sidx].psel    <= 1'b0;
L134                for (int j=0;j<N_SPORT;j++) begin
L135                  o_apb_m2s[j].penable  <= 1'b0;
L136                  o_apb_m2s[j].pwrite   <= 1'b0;
L137                  o_apb_m2s[j].paddr    <= 0;
L138                  o_apb_m2s[j].pwdata   <= 0;
L139                end
L140              state <= DELAY;
L141          end
L142          else if (o_apb_m2s[apb_sidx].penable) begin
L143            if (apb_pready) begin
L144              o_apb_m2s[apb_sidx].psel    <= 1'b0;
L145              for (int j=0;j<N_SPORT;j++) begin
L146                o_apb_m2s[j].penable  <= 1'b0;
L147                o_apb_m2s[j].pwrite   <= 1'b0;
L148                o_apb_m2s[j].paddr    <= 0;
L149                o_apb_m2s[j].pwdata   <= 0;
L150              end
L151              state <= DELAY;
L152            end
L153            else begin
L154              for (int j=0;j<N_SPORT;j++) begin
L155                o_apb_m2s[j].penable  <= 1'b1;
L156              end
L157            end
L158          end
L159          else begin
L160            for (int j=0;j<N_SPORT;j++) begin
L161              o_apb_m2s[j].penable  <= 1'b1;
L162            end
L163          end
L164            delay_cnt <= '0;
L165          end
L166          DELAY: begin  // Add delay so that the requested packet can queue up another command to keep arbitration
L167            delay_cnt  <= delay_cnt + 1;
L168            state      <= (delay_cnt == 4'd10) ? IDLE : DELAY;
L169          end
L170          endcase
L171      end
L172    end

L177  always_comb begin
L178    apb_sidx = N_SPORT > i_apb_m2s[apb_midx].paddr[W_OFSET+W_SW-1:W_OFSET] ?
L179                i_apb_m2s[apb_midx].paddr[W_OFSET+W_SW-1:W_OFSET]           :
L180                0;
L181  end

L188    always_comb begin
L189      apb_pserr = 0;
L190      apb_pready = 0;
L191      apb_prdata = 0;
L192      for (int k=0;k<N_SPORT;k++) begin
L193        apb_pserr  = apb_pserr  | i_apb_s2m[k].pserr;
L194        apb_pready = apb_pready | i_apb_s2m[k].pready;
L195        apb_prdata = apb_prdata | i_apb_s2m[k].prdata;
L196      end
L197  
L198      apb_pserr  = i_apb_timeout ? 1'b1         : apb_pserr;
L199      apb_pready = !i_apb_m2s[apb_midx].penable ? '0 : i_apb_timeout ? 1'b1         : apb_pready;
L200      apb_prdata = i_apb_timeout ? 32'hBADADD12 : apb_prdata;
L201    end

L204    always_comb begin
L205      apb_pserr  = i_apb_timeout ? 1'b1         : (state == REQUESTED) ? i_apb_s2m[apb_sidx].pserr : 1'b0;
L206      apb_pready = !i_apb_m2s[apb_midx].penable ? '0 : i_apb_timeout ? 1'b1         :
L207                    (((state_prev == IDLE) || (state_prev == DELAY)) ? 1'b0 : i_apb_s2m[apb_sidx].pready);
L208      apb_prdata = i_apb_timeout ? 32'hBADADD12 : i_apb_s2m[apb_sidx].prdata;
L209    end

L212    always_comb begin
L213      apb_pserr  = i_apb_timeout ? 1'b1         : i_apb_s2m[apb_sidx].pserr;
L214      apb_pready = !i_apb_m2s[apb_midx].penable ? '0 : i_apb_timeout ? 1'b1 : i_apb_s2m[apb_sidx].pready;
L215      apb_prdata = i_apb_timeout  ? 32'hBADADD12 : i_apb_s2m[apb_sidx].prdata;
L216    end

L219  always_comb begin
L220    o_apb_s2m = '{default:0};
L221    o_apb_s2m[apb_midx].pserr  = apb_pserr;
L222    o_apb_s2m[apb_midx].pready = apb_pready;
L223    o_apb_s2m[apb_midx].prdata = apb_prdata;
L224  end
```

行號連結：[L58](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L58-L58)、[L60](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L60-L72)、[L83](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L83-L90)、[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L104-L104)、[L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L106-L172)、[L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L177-L181)、[L188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L188-L201)、[L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L204-L209)、[L212](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L212-L216)、[L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L219-L224)

</details>
