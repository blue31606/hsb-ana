# `vec_to_axis_dyn_len`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`ptp_egress`](../ptp_top/ptp_egress.md) › [`vec_to_axis_dyn_len`](vec_to_axis_dyn_len.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`vec_to_axis_dyn_len`](vec_to_axis_dyn_len.md)。

## 概要

長度可變版本的 vec_to_axis：`trigger` 上升沿時鎖存 `data`、`tuser` 與 `byte_len`，算出要送幾拍（`r_d_cycles`，不足一拍算一拍）與最後一拍的 `tkeep`（`~('1 << byte_len 的餘數)`）。之後每拍送 `r_data` 的第 `cnt` 段，最後一拍拉 `tlast`；長度剛好是整拍倍數時最後一拍 `tkeep` 全 1。`tuser` 整包都帶著觸發時的值，`is_busy` 表示正在送。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `byte_len`、`data`、`trigger`、`tuser` |
| → | `其他（輸出埠）` | `is_busy` |
| → | `o_axis_tx_*（輸出埠）` | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |

### 原始碼

**宣告**

```systemverilog
L52   logic [D_CYCLES*AXI_DWIDTH-1:0] r_data;
L53   logic [$clog2(D_CYCLES+1)+1:0]  cnt;
L54   logic                           r_trigger;
L55   logic                           r_busy;
L56   logic                           r_is_busy;
L57   logic [$clog2(D_CYCLES+1)-1:0]  r_d_cycles;
L58   logic [AXI_DWIDTH/8-1:0]        r_tkeep_val;
L59   logic [W_USER-1:0]              r_tuser;
L60   logic                           r_partial_last;
L61   logic                           extra_cycle;
L62   logic [AXI_TKEEP_WIDTH-1:0]     byte_len_rem;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv)）

```systemverilog
L63   assign byte_len_rem = AXI_TKEEP_WIDTH'(byte_len);

L64   assign extra_cycle = AXI_TKEEP>1 ? byte_len_rem != '0 : 1'b0;

L66   always_ff @(posedge clk) begin
L67     if (rst) begin
L68       vec_state               <= AXI_IDLE;
L69       cnt                     <= '0;
L70       r_d_cycles              <= '0;
L71       r_data                  <= '0;
L72       r_trigger               <= '0;
L73       r_busy                  <= '0;
L74       r_is_busy               <= '0;
L75       r_tkeep_val             <= '1;
L76       r_tuser                 <= '0;
L77       r_partial_last          <= 1'b0;
L78     end
L79     else begin
L80       r_trigger <= trigger;
L81       r_is_busy <= (r_busy || ({r_trigger,trigger} == 2'b01));
L82       case(vec_state)
L83         AXI_IDLE:   begin
L84           cnt                     <= '0;
L85           if ({r_trigger,trigger} == 2'b01) begin
L86             r_data              <= {'0,data};
L87             r_d_cycles          <= byte_len <= AXI_TKEEP ? 1 :
L88                                    (byte_len >> $clog2(AXI_TKEEP)) + extra_cycle;
L89             r_tuser             <= tuser;
L90             r_partial_last      <= extra_cycle;
L91             vec_state           <= (byte_len <= AXI_TKEEP) ? AXI_LAST : AXI_SEND;
L92             r_tkeep_val         <= ~('1 << byte_len_rem);
L93             r_busy              <= '1;
L94           end
L95         end
L96         AXI_SEND: begin
L97           if (i_axis_tx_tready) begin
L98             cnt                     <= cnt + 1'b1;
L99             vec_state               <= (cnt == r_d_cycles-2) ? AXI_LAST : vec_state ;
L100          end
L101        end
L102        AXI_LAST: begin
L103          vec_state               <= i_axis_tx_tready ? AXI_IDLE : vec_state;
L104          r_busy                  <= !i_axis_tx_tready;
L105        end
L106        default: begin
L107          vec_state               <= AXI_IDLE;
L108        end
L109      endcase
L110    end
L111  end

L113  assign o_axis_tx_tdata  = (vec_state == AXI_IDLE) ? '0 : {r_data[AXI_DWIDTH*cnt+:AXI_DWIDTH]};

L114  assign o_axis_tx_tlast  = (vec_state == AXI_LAST);

L115  assign o_axis_tx_tvalid = (vec_state != AXI_IDLE);

L116  assign o_axis_tx_tkeep  = o_axis_tx_tlast && r_partial_last ? r_tkeep_val : '1;

L117  assign o_axis_tx_tuser  = (vec_state != AXI_IDLE) ? r_tuser : '0;

L118  assign is_busy          = r_is_busy;
```

行號連結：[L63](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv#L63-L63)、[L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv#L64-L64)、[L66](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv#L66-L111)、[L113](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv#L113-L113)、[L114](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv#L114-L114)、[L115](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv#L115-L115)、[L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv#L116-L116)、[L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv#L117-L117)、[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis_dyn_len.sv#L118-L118)

</details>
