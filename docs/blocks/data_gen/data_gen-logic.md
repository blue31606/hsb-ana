# `data_gen`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`data_gen`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`data_gen`](README.md)。

## 概要

測試資料產生器的狀態機（`i_sif_clk`）。IDLE：在 PPS 同步模式下等 `pps` 且已致能才開始，否則等致能位元的上升沿。GEN_DATA：用 `output_div_cnt` 累加 `output_div` 做速率分頻——累加器最高位翻轉（`div_msb != div_msb_r`）時才送一拍（`output_ena`），每送一拍 `data_gen_counter` 加 `W_KEEP` byte；計數達 `data_gen_size` 且非連續模式時送 `tlast` 進 DONE；致能被關掉時也立即送 `tlast` 收尾。DONE 等下游接受後回 IDLE。PRBS 模式下 `crc`（31 bit LFSR，種子 `prbs_seed`，在致能上升沿載入）每送一拍前進一次，輸出取 `crc_next` 的反相當資料；`tkeep` 在送資料時全 1，`tuser` 固定 0。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_prbs_lfsr_hc` | `crc_next` |
| ← | `其他（輸入埠）` | `i_pps` |
| → | `u_axis_buffer` | `axis_tkeep`、`axis_tlast`、`axis_tuser` |
| → | `u_prbs_lfsr_hc` | `crc` |
| → | `u_s_data_gen_apb_reg` | `stat_reg` |

### 原始碼

**宣告**

```systemverilog
L46   logic [31:0]            ctrl_reg  [sen_rx_data_gen_nctrl];
L47   logic [31:0]            stat_reg  [sen_rx_data_gen_nstat];
L51   logic                   axis_tvalid;
L52   logic [W_DATA-1:0]      axis_tdata;
L53   logic [W_KEEP-1:0]      axis_tkeep;
L54   logic                   axis_tuser;
L55   logic                   axis_tlast;
L56   logic                   axis_tready;
L57   logic                   output_ena;
L58   logic                   data_gen_ena;
L59   logic                   cont_mode;
L60   logic                   data_gen_ena_q;
L61   logic                   data_gen_ena_posedge;
L62   logic                   data_gen_ena_negedge;
L63   logic                   prbs_mode;
L64   logic                   cnt_mode;
L65   logic [GEN_DWIDTH-1:0]  prbs_dout;
L66   logic [    W_DATA-1:0]  prbs_dout_vec;
L67   logic [          31:0]  prbs_seed;
L68   logic [GEN_DWIDTH-1:0]  counter_gen;
L69   logic [    W_DATA-1:0]  counter_vec;
L70   logic                   div_msb;
L71   logic                   div_msb_r;
L73   logic [           3:0]  output_div;
L74   logic [           4:0]  output_div_cnt;
L77   logic [          15:0]  output_div;
L78   logic [          16:0]  output_div_cnt;
L81   logic [          31:0]  data_gen_size;
L82   logic [          31:0]  data_gen_counter;
L83   logic                   pps_sync_mode;
L84   logic                   pps;
L216  logic [30:0]           crc;
L217  logic [30:0]           crc_next;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv)）

```systemverilog
L49   assign stat_reg = '{default:0};

L75   assign div_msb = output_div_cnt[4];

L79   assign div_msb = output_div_cnt[16];

L86   assign data_gen_ena  = ctrl_reg[sen_rx_data_gen_ena][0];

L87   assign cont_mode     = ctrl_reg[sen_rx_data_gen_ena][1];

L88   assign prbs_mode     = ctrl_reg[sen_rx_data_gen_mode][1:0] == 2'd0;

L89   assign cnt_mode      = ctrl_reg[sen_rx_data_gen_mode][1:0] == 2'd1;

L90   assign data_gen_size = ctrl_reg[sen_rx_data_gen_size][31:0];

L91   assign output_div    = ctrl_reg[sen_rx_data_gen_output_rate][15:0];

L93   assign prbs_seed = ctrl_reg[sen_rx_prbs_seed];

L95   assign pps_sync_mode = 1'b0;

L98   assign pps = i_pps;

L118  always_ff @(posedge i_sif_clk) begin
L119    if (i_sif_rst) begin
L120      data_gen_ena_q <= 1'b0;
L121    end
L122    else begin
L123      data_gen_ena_q <= data_gen_ena;
L124    end
L125  end

L127  assign data_gen_ena_posedge = data_gen_ena  && !data_gen_ena_q;

L128  assign data_gen_ena_negedge = !data_gen_ena && data_gen_ena_q;

L140  always_ff @(posedge i_sif_clk) begin
L141    if (i_sif_rst) begin
L142      data_gen_counter <= '0;
L143      axis_tlast       <= 1'b0;
L144      output_ena       <= 1'b0;
L145      output_div_cnt   <= '0;
L146      div_msb_r        <= 1'b0;
L147      state            <= IDLE;
L148    end
L149    else begin
L150      div_msb_r <= div_msb;
L151      case (state)
L152        IDLE: begin
L153          data_gen_counter <= '0;
L154          output_div_cnt   <= '0;
L155          axis_tlast       <= 1'b0;
L156          if (pps_sync_mode) begin
L157            if (pps && data_gen_ena) begin
L158              state <= GEN_DATA;
L159            end
L160          end else if (data_gen_ena_posedge) begin
L161              state <= GEN_DATA;
L162          end else begin
L163              state <= IDLE;
L164          end
L165        end
L166        GEN_DATA: begin
L167          if (data_gen_ena_negedge) begin
L168            axis_tlast     <= 1'b1;
L169            output_ena     <= 1'b1;
L170            state          <= DONE;
L171          end
L172          else begin
L173            output_div_cnt     <= output_div_cnt + output_div;
L174            if (axis_tready) begin
L175              if (div_msb != div_msb_r) begin
L176                output_ena         <= 1'b1;
L177                data_gen_counter   <= data_gen_counter + W_KEEP;
L178                if ((data_gen_counter + W_KEEP >= data_gen_size) & !cont_mode) begin
L179                  axis_tlast     <= 1'b1;
L180                  state          <= DONE;
L181                end
L182                else begin
L183                  axis_tlast     <= 1'b0;
L184                  state          <= GEN_DATA;
L185                end
L186              end
L187              else begin
L188                output_ena       <= 1'b0;
L189              end
L190            end
L191            else begin
L192              output_ena       <= output_ena;
L193            end
L194          end
L195        end
L196        DONE: begin
L197          if (axis_tready) begin
L198            data_gen_counter <= '0;
L199            axis_tlast       <= 1'b0;
L200            output_ena       <= 1'b0;
L201            state            <= IDLE;
L202          end
L203        end
L204        default: begin
L205          state <= IDLE;
L206        end
L207      endcase
L208    end
L209  end

L219  always @(posedge i_sif_clk) begin
L220    if (i_sif_rst) begin
L221      crc <= '0;
L222    end
L223    else begin
L224      if (data_gen_ena_posedge) begin
L225        crc <= prbs_seed[30:0];
L226      end
L227      else if (prbs_mode && output_ena && axis_tready) begin
L228        crc <= crc_next;
L229      end
L230    end
L231  end

L242  assign prbs_dout = ~crc_next[GEN_DWIDTH-1:0];

L248  always_ff @(posedge i_sif_clk) begin
L249    if (i_sif_rst) begin
L250      counter_gen              <= '0;
L251    end
L252    else begin
L253      if (cnt_mode) begin
L254        if (output_ena && axis_tready) begin
L255          counter_gen          <= counter_gen + NUM_REPEATS;
L256        end
L257      end
L258      else begin
L259        counter_gen            <= '0;
L260      end
L261    end
L262  end

L267    always_comb begin
L268      counter_vec  [(GEN_DWIDTH*(k+1))-1:GEN_DWIDTH*k] = counter_gen + k;
L269      // Offset replication: each segment gets prbs_dout + offset
L270      prbs_dout_vec[(GEN_DWIDTH*(k+1))-1:GEN_DWIDTH*k] = prbs_dout + k;
L271    end

L275  assign  axis_tdata        = output_ena ? (cnt_mode ? counter_vec : prbs_mode ? prbs_dout_vec : 0) : 0;

L276  assign  axis_tvalid       = output_ena && (prbs_mode || cnt_mode);

L277  assign  axis_tkeep        = output_ena ? '1 : '0;

L278  assign  axis_tuser        = 1'b0;

L280  assign  o_data_gen_axis_mux = data_gen_ena;
```

行號連結：[L49](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L49-L49)、[L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L75-L75)、[L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L79-L79)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L86-L86)、[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L87-L87)、[L88](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L88-L88)、[L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L89-L89)、[L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L90-L90)、[L91](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L91-L91)、[L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L93-L93)、[L95](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L95-L95)、[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L98-L98)、[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L118-L125)、[L127](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L127-L127)、[L128](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L128-L128)、[L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L140-L209)、[L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L219-L231)、[L242](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L242-L242)、[L248](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L248-L262)、[L267](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L267-L271)、[L275](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L275-L275)、[L276](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L276-L276)、[L277](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L277-L277)、[L278](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L278-L278)、[L280](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L280-L280)

</details>
