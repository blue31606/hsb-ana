# `ctrl_bus_evt_int`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](ctrl_bus_evt_int-logic.svg)](ctrl_bus_evt_int-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `int_to_axis` | `axis_is_busy` |
| ← | `u_ctrl_evt_fifo` | `evt_fifo_aempty`、`evt_fifo_afull`、`evt_fifo_empty`、`evt_fifo_full`、`evt_fifo_over`、`evt_fifo_rdval`、`evt_fifo_under` |
| ← | `data_glitch_filter` | `evt_vec_sync` |
| → | `u_ctrl_evt_fifo` | `evt_fifo_rden` |
| → | `int_det_sync_inst` | `int_det_apb` |
| → | `其他（輸出埠）` | `o_pld_len` |
| → | `int_to_axis` | `trigger` |

## 宣告

```systemverilog
L81   logic [W_EVENT-1:0]    evt_vec_sync;
L187  logic  [W_EVENT-1:0] int_det_apb;
L294  logic              evt_fifo_full;
L295  logic              evt_fifo_afull;
L296  logic              evt_fifo_over;
L297  logic              evt_fifo_rden;
L299  logic              evt_fifo_rdval;
L300  logic              evt_fifo_empty;
L301  logic              evt_fifo_aempty;
L302  logic              evt_fifo_under;
L304  logic                 trigger;
L305  logic                 axis_is_busy;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv)）：

```systemverilog
L137  assign o_pld_len = 18;

L191  always_ff @(posedge pclk) begin
L192    if (rst) begin
L193      evt_vec_q               <= '0;
L194      int_det                 <= '0;
L195      int_active              <= '0;
L196      clear_event_mask_q      <= '0;
L197      int_det_apb             <= '0;
L198    end
L199    else begin
L200      evt_vec_q               <= evt_vec_sync;
L201      clear_event_mask_q      <= clear_event_mask;
L202      int_det_apb             <= int_det & apb_interrupt_en;
L203      for (i=0;i<W_EVENT;i=i+1) begin
L204        if (!int_active[i]) begin
L205          if (rising_mask[i] && falling_mask[i]) begin
L206            int_det[i]    <= (evt_vec_sync[i] != evt_vec_q[i]);
L207            int_active[i] <= (evt_vec_sync[i] != evt_vec_q[i]);
L208          end
L209          else if (rising_mask[i]) begin
L210            int_det[i]    <= (evt_vec_sync[i] && !evt_vec_q[i]);
L211            int_active[i] <= (evt_vec_sync[i] && !evt_vec_q[i]);
L212          end
L213          else if (falling_mask[i]) begin
L214            int_det[i]    <= (!evt_vec_sync[i] && evt_vec_q[i]);
L215            int_active[i] <= (!evt_vec_sync[i] && evt_vec_q[i]);
L216          end
L217          else begin
L218            int_det[i]    <= '0;
L219            int_active[i] <= int_active[i];
L220          end
L221        end
L222        else begin
L223          int_det[i]    <= '0;
L224          int_active[i] <= (clear_event_mask[i] && !clear_event_mask_q[i]) ? '0 : int_active[i];
L225        end
L226      end
L227    end
L228  end

L330  assign evt_fifo_wren        = |int_det && ~evt_fifo_full;

L349  always_ff @(posedge pclk) begin
L350    if (rst) begin
L351      evt_state               <= IDLE;
L352      host_idx                <= '0;
L353      evt_fifo_rden           <= 0;
L354    end
L355    else begin
L356      case(evt_state)
L357        IDLE:   begin
L358          evt_state     <= (!evt_fifo_empty && !evt_fifo_rden) ? TRIG : IDLE;
L359          evt_fifo_rden <= (!evt_fifo_empty && !evt_fifo_rden);
L360        end
L361        TRIG: begin
L362          evt_state     <= XFER;
L363          evt_fifo_rden <= '0;
L364        end
L365        XFER: begin
L366          if (!axis_is_busy) begin
L367            if (host_idx < (NUM_HOST-1)) begin
L368              evt_state    <= TRIG;
L369              host_idx     <= host_idx + 1'b1;
L370            end
L371            else begin
L372              evt_state <= IDLE;
L373              host_idx  <= '0;
L374            end
L375          end
L376        end
L377        default: begin
L378          evt_state    <= IDLE;
L379        end
L380      endcase
L381    end
L382  end

L409  assign trigger = (evt_state == TRIG);
```

行號連結：[L137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L137-L137)、[L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L191-L228)、[L330](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L330-L330)、[L349](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L349-L382)、[L409](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L409-L409)
