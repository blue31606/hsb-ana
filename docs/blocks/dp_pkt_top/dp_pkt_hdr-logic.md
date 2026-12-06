# `dp_pkt_hdr`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › [`dp_pkt_hdr`](dp_pkt_hdr.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`dp_pkt_hdr`](dp_pkt_hdr.md)。

## 概要

把封包 header 以 AXI-Stream 送出（header 在資料之前）。依 `i_header_type` 選擇 header 內容與長度：`000` RoCE header；`?01` CoE header；`010` metadata + 立即值（`i_wr_imm`）+ RoCE header；`?11` metadata + CoE header；`100` 立即值 + RoCE header（WRITE with IMM）。每種型式有固定的拍數（`HDR_xx_CYCLES`）與最後一拍 `tkeep`（`HDR_xx_TKEEP`）。`i_trigger` 上升沿啟動：AXI_SEND 每拍送 `hdr` 的第 `cnt` 段，下游 ready 才前進，`is_last` 依型式判斷倒數第二拍以便下一拍拉 `tlast`；AXI_LAST 送完回 IDLE。`tuser` 在觸發時取 `i_tuser`，整個 header 期間保持。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_coe_header`、`i_header_type`、`i_metadata`、`i_roce_header`、`i_trigger`、`i_wr_imm` |
| ← | `i_*（輸入埠）` | `i_tuser` |
| → | `u_axis_reg` | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |

### 原始碼

**宣告**

```systemverilog
L49   logic [W_DATA-1:0] r_axis_tdata;
L50   logic              r_axis_tlast;
L51   logic              r_axis_tready;
L52   logic [W_KEEP-1:0] r_axis_tkeep;
L53   logic [W_USER-1:0] r_axis_tuser;
L54   logic              r_axis_tvalid;
L61   logic [W_HDR-1:0] hdr;
L105  logic [HDR_00_VEC_WIDTH-1:0]  hdr_00;
L106  logic [HDR_01_VEC_WIDTH-1:0]  hdr_01;
L107  logic [HDR_10_VEC_WIDTH-1:0]  hdr_10;
L108  logic [HDR_11_VEC_WIDTH-1:0]  hdr_11;
L109  logic [HDR_100_VEC_WIDTH-1:0] hdr_100;
L125  logic [$clog2(HDR_10_WIDTH+1)+1:0]  cnt;
L126  logic                               r_trigger;
L127  logic                               r_busy;
L128  logic                               is_last;
L129  logic [W_KEEP-1:0]                  tkeep;
L130  logic                               data_is_zero;
L131  logic                               is_valid;
L132  logic [W_USER-1:0]                  tuser;
L133  logic                               is_last_r;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv)）

```systemverilog
L111  assign hdr_00  = {'0,i_roce_header};

L112  assign hdr_01  = {'0,i_coe_header};

L113  assign hdr_10  = {'0,{i_metadata,i_wr_imm,i_roce_header}};

L114  assign hdr_11  = {'0,{i_metadata,i_coe_header}};

L115  assign hdr_100 = {i_wr_imm,i_roce_header};

L135  always_ff @(posedge i_clk) begin
L136    if (i_rst) begin
L137      cnt <= '0;
L138    end
L139    else begin
L140      cnt <= (data_is_zero) ? '0 : (cnt + r_axis_tready);
L141    end
L142  end

L145  always_ff @(posedge i_clk) begin
L146    if (i_rst) begin
L147      vec_state               <= AXI_IDLE;
L148      r_trigger               <= '0;
L149      r_busy                  <= '0;
L150      data_is_zero            <= '1;
L151      is_valid                <= '0;
L152      tuser                   <= '0;
L153      is_last_r               <= '0;
L154    end
L155    else begin
L156      r_trigger <= i_trigger;
L157      case (vec_state)
L158        AXI_IDLE: begin
L159          if ({r_trigger,i_trigger} == 2'b01) begin
L160            vec_state           <=  is_last ? AXI_LAST : AXI_SEND;
L161            is_last_r           <= is_last;
L162            r_busy              <= '1;
L163            data_is_zero        <= '0;
L164            is_valid            <= '1;
L165            tuser               <= i_tuser;
L166          end
L167        end
L168        AXI_SEND: begin
L169          if (r_axis_tready) begin
L170            vec_state               <= is_last     ? AXI_LAST : vec_state;
L171            is_last_r               <= is_last;
L172          end
L173        end
L174        AXI_LAST: begin
L175          vec_state               <= r_axis_tready ? AXI_IDLE : vec_state;
L176          r_busy                  <= !r_axis_tready;
L177          data_is_zero            <= r_axis_tready;
L178          is_valid                <= !r_axis_tready;
L179          is_last_r               <= !r_axis_tready;
L180          tuser                   <= r_axis_tready ? '0 : tuser;
L181        end
L182        default: begin
L183          vec_state               <= AXI_IDLE;
L184          is_valid                <= '0;
L185          is_last_r               <= '0;
L186          tuser                   <= '0;
L187        end
L188      endcase
L189    end
L190  end

L194  always_comb begin
L195    is_last = '0;
L196    casez(i_header_type)
L197      3'b000: is_last = (vec_state == AXI_IDLE) ? (HDR_00_CYCLES == 1)  : (cnt == HDR_00_CYCLES-2);
L198      3'b?01: is_last = (vec_state == AXI_IDLE) ? (HDR_01_CYCLES == 1)  : (cnt == HDR_01_CYCLES-2);
L199      3'b010: is_last = (vec_state == AXI_IDLE) ? (HDR_10_CYCLES == 1)  : (cnt == HDR_10_CYCLES-2);
L200      3'b?11: is_last = (vec_state == AXI_IDLE) ? (HDR_11_CYCLES == 1)  : (cnt == HDR_11_CYCLES-2);
L201      3'b100: is_last = (vec_state == AXI_IDLE) ? (HDR_100_CYCLES == 1) : (cnt == HDR_100_CYCLES-2);
L202    endcase
L203  end

L205  always_comb begin
L206    tkeep = '0;
L207    casez(i_header_type)
L208      3'b000: tkeep = HDR_00_TKEEP;
L209      3'b?01: tkeep = HDR_01_TKEEP;
L210      3'b010: tkeep = HDR_10_TKEEP;
L211      3'b?11: tkeep = HDR_11_TKEEP;
L212      3'b100: tkeep = HDR_100_TKEEP;
L213    endcase
L214  end

L217  always_comb begin
L218    hdr = '0;
L219    casez (i_header_type)
L220      3'b000: hdr = {'0,hdr_00};
L221      3'b?01: hdr = {'0,hdr_01};
L222      3'b010: hdr = {'0,hdr_10};
L223      3'b?11: hdr = {'0,hdr_11};
L224      3'b100: hdr = {'0,hdr_100};
L225    endcase
L226  end

L228  assign r_axis_tdata = hdr[W_DATA*cnt+:W_DATA];

L230  assign r_axis_tlast  = is_last_r;

L231  assign r_axis_tvalid = is_valid;

L232  assign r_axis_tkeep  = r_axis_tlast ? tkeep : '1;

L233  assign r_axis_tuser  = tuser;

L250  assign o_busy       = r_busy || o_axis_tvalid;
```

行號連結：[L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L111-L111)、[L112](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L112-L112)、[L113](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L113-L113)、[L114](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L114-L114)、[L115](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L115-L115)、[L135](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L135-L142)、[L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L145-L190)、[L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L194-L203)、[L205](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L205-L214)、[L217](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L217-L226)、[L228](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L228-L228)、[L230](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L230-L230)、[L231](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L231-L231)、[L232](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L232-L232)、[L233](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L233-L233)、[L250](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L250-L250)

</details>
