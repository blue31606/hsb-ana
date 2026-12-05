# `data_gen`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`data_gen`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](data_gen-logic.svg)](data_gen-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_prbs_lfsr_hc` | `crc_next` |
| ← | `其他（輸入埠）` | `i_pps` |
| → | `u_axis_buffer` | `axis_tkeep`、`axis_tlast`、`axis_tuser` |
| → | `u_prbs_lfsr_hc` | `crc` |
| → | `u_s_data_gen_apb_reg` | `stat_reg` |

## 宣告

```systemverilog
L47   logic [31:0]            stat_reg  [sen_rx_data_gen_nstat];
L53   logic [W_KEEP-1:0]      axis_tkeep;
L54   logic                   axis_tuser;
L55   logic                   axis_tlast;
L216  logic [30:0]           crc;
L217  logic [30:0]           crc_next;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv)）：

```systemverilog
L49   assign stat_reg = '{default:0};

L98   assign pps = i_pps;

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

L277  assign  axis_tkeep        = output_ena ? '1 : '0;

L278  assign  axis_tuser        = 1'b0;
```

行號連結：[L49](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L49-L49)、[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L98-L98)、[L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L140-L209)、[L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L219-L231)、[L242](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L242-L242)、[L277](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L277-L277)、[L278](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L278-L278)
