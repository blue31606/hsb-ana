# `pause_gen`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`pause_gen`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](pause_gen-logic.svg)](pause_gen-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `heartbeat` |
| → | `pause_to_axis` | `en_pause` |
| → | `o_axis_*（輸出埠）` | `o_axis_tuser` |

## 宣告

```systemverilog
L77   logic en_pause;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv)）：

```systemverilog
L85   always_ff @(posedge pclk) begin
L86     if (rst) begin
L87       state           <= IDLE;
L88       en_pause        <= 1'b0;
L89     end
L90     else begin
L91       if ({start_d1, i_start} == 2'b10) begin
L92         state    <= RESUME_TRAFFIC;
L93         en_pause <= 1'b0;
L94       end
L95       else begin
L96         case(state)
L97           IDLE: begin
L98             state       <= i_start && ~o_busy ? LOAD : IDLE;
L99             en_pause    <= i_start && ~o_busy ? 1'b1 : 1'b0;
L100          end
L101          LOAD: begin
L102            state       <= |cnt_quanta ? CNT_QUANTA : LOAD;
L103            en_pause    <= 1'b1;
L104          end
L105          CNT_QUANTA: begin
L106            state       <= is_quanta_zero ? DONE : CNT_QUANTA;
L107            en_pause    <= 1'b1;
L108          end
L109          RESUME_TRAFFIC: begin
L110            state       <= DONE;
L111            en_pause    <= 1'b1;
L112          end
L113          DONE: begin
L114            state      <= IDLE;
L115            en_pause   <= 1'b0;
L116          end
L117          default: begin
L118            state      <= IDLE;
L119            en_pause   <= 1'b0;
L120          end
L121        endcase
L122      end
L123    end
L124  end

L193  assign o_axis_tuser = '0;

L201  always_ff @(posedge pclk) begin
L202    if (rst) begin
L203      heartbeat_sync                <= '0;
L204      pause_cnt                     <= '0;
L205      pause_per_sec_cnt             <= '0;
L206      idle_reg                      <= 0;
L207    end
L208    else begin
L209      heartbeat_sync                <= {heartbeat_sync[1:0], heartbeat};
L210      idle_reg                      <= (state == IDLE);
L211      if (heartbeat_sync[1] && !heartbeat_sync[2]) begin
L212        pause_cnt                   <= '0;
L213        pause_per_sec_cnt           <= pause_cnt;
L214      end
L215      else if (state != IDLE && idle_reg) begin           //Count pauses at falling edge of IDLE state.
L216        pause_cnt                   <= pause_cnt + 1'b1;
L217      end
L218    end
L219  end
```

行號連結：[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L85-L124)、[L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L193-L193)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L201-L219)
