# `vec_to_axis`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`pause_gen`](../pause_gen/README.md) › [`vec_to_axis`](vec_to_axis.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`vec_to_axis`](vec_to_axis.md)。

## 概要

把一個固定長度的向量送成 AXI-Stream 封包。`trigger` 上升沿啟動：資料佔 `D_CYCLES` 拍，必要時再補 `P_CYCLES - D_CYCLES` 拍 padding。狀態機 AXI_SEND（送資料，下游 ready 才前進）→ AXI_PAD（補零）→ AXI_PAD_LAST / AXI_LAST（最後一拍拉 `tlast`，`tkeep` 用參數 `TKEEP_VAL`）→ AXI_IDLE。`is_busy` 從觸發那拍到最後一拍被接受為止都是 1，上層據此避免重複觸發。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `trigger` |
| → | `其他（輸出埠）` | `is_busy` |
| → | `o_axis_tx_*（輸出埠）` | `o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tvalid` |

### 原始碼

**宣告**

```systemverilog
L57   logic [D_CYCLES*AXI_DWIDTH-1:0] r_data;
L58   logic [$clog2(P_CYCLES+1)+1:0]  cnt;
L59   logic                           r_trigger;
L60   logic                           r_busy;
L61   logic                           r_is_busy;
L77   logic is_last;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv)）

```systemverilog
L68       always_ff @(posedge clk) begin
L69         r_data <= (vec_state == AXI_IDLE) ? {'0,data} : r_data;
L70       end

L73       assign r_data = {'0,data};

L79   always_ff @(posedge clk) begin
L80     if (rst) begin
L81       vec_state               <= AXI_IDLE;
L82       cnt                     <= '0;
L83       r_trigger               <= '0;
L84       r_busy                  <= '0;
L85       r_is_busy               <= '0;
L86       is_last                 <= '0;
L87     end
L88     else begin
L89       r_trigger <= trigger;
L90       r_is_busy <= (r_busy || ({r_trigger,trigger} == 2'b01));
L91       case(vec_state)
L92         AXI_IDLE:   begin
L93           cnt                     <= '0;
L94           if ({r_trigger,trigger} == 2'b01) begin
L95             is_last             <= ((D_CYCLES == 1) && (P_CYCLES == 1));
L96             vec_state           <=  ((D_CYCLES == 1) && (P_CYCLES == 1)) ? AXI_LAST : AXI_SEND;
L97             r_busy              <= '1;
L98           end
L99           else begin
L100            is_last                 <= '0;
L101          end
L102        end
L103        AXI_SEND: begin
L104          if (i_axis_tx_tready) begin
L105            cnt                     <= cnt + 1'b1;
L106            if (P_CYCLES == D_CYCLES) begin
L107              vec_state               <= (cnt == D_CYCLES-2) ? AXI_LAST : vec_state ;
L108              is_last                 <= (cnt == D_CYCLES-2);
L109            end
L110            else if (P_CYCLES == (D_CYCLES+1)) begin
L111              is_last                 <= (cnt == D_CYCLES-1);
L112              vec_state               <= (cnt == D_CYCLES-1) ? AXI_PAD_LAST : vec_state ;
L113            end
L114            else begin
L115              vec_state               <= (cnt == D_CYCLES-1) ? AXI_PAD : vec_state ;
L116            end
L117          end
L118        end
L119        AXI_PAD: begin
L120          if (i_axis_tx_tready) begin
L121            cnt                     <= cnt + 1'b1;
L122            is_last                 <= (cnt == P_CYCLES-2);
L123            vec_state               <= (cnt == P_CYCLES-2) ? AXI_PAD_LAST : vec_state ;
L124          end
L125        end
L126        AXI_PAD_LAST: begin
L127          vec_state               <= i_axis_tx_tready ? AXI_IDLE : vec_state;
L128          r_busy                  <= !i_axis_tx_tready;
L129          is_last                 <= i_axis_tx_tready ? '0 : '1;
L130        end
L131        AXI_LAST: begin
L132          vec_state               <= i_axis_tx_tready ? AXI_IDLE : vec_state;
L133          r_busy                  <= !i_axis_tx_tready;
L134          is_last                 <= i_axis_tx_tready ? '0 : '1;
L135        end
L136        default: begin
L137          vec_state               <= AXI_IDLE;
L138        end
L139      endcase
L140    end
L141  end

L143  assign o_axis_tx_tdata  = (vec_state == AXI_PAD || vec_state == AXI_PAD_LAST ||  vec_state == AXI_IDLE) ? '0 :
L144                              r_data[AXI_DWIDTH*cnt+:AXI_DWIDTH];

L145  assign o_axis_tx_tlast  = is_last;

L146  assign o_axis_tx_tvalid = (vec_state != AXI_IDLE);

L147  assign o_axis_tx_tkeep  = o_axis_tx_tlast ? TKEEP_VAL : '1;

L148  assign o_axis_tx_tuser  = (vec_state != AXI_IDLE) ? tuser : '0;

L149  assign is_busy          = r_is_busy;
```

行號連結：[L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L68-L70)、[L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L73-L73)、[L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L79-L141)、[L143](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L143-L144)、[L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L145-L145)、[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L146-L146)、[L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L147-L147)、[L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L148-L148)、[L149](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L149-L149)

</details>
