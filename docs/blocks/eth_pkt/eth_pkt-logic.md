# `eth_pkt`：DP 間隔・MAC 逾時・統計

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](README.md) › **DP 間隔・MAC 逾時・統計**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`eth_pkt`](README.md)。

## 概要

Data Plane 封包間隔控制、MAC 逾時偵測與統計計數。

## 運作

本層邏輯圍繞仲裁器 `u_data_cmd_arb`（`axis_arb`，`ARB_TYPE = "PRIORITY"`，`SKID = 5'b01011`）的前後。

#### 輸入 0 的背靠背間隔（[L98–L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L98-L108)）

`data0_tlast_r` 在輸入 0 的 tlast 成交後拉高一拍（且不連續兩拍）。這一拍中，輸入 0 的 `tvalid` 送進仲裁器前被遮掉（`i_axis_tvalid_mux[0] = tvalid[0] & ~data0_tlast_r`），回給上游的 `tready[0]` 也被遮掉。結果是輸入 0 每個封包結束後至少空一拍，仲裁器可在這一拍改選其他輸入。

#### PTP 送出通知（[L136–L149](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L136-L149)）

仲裁輸出的封包最後一拍成交、且來源索引 `arb_idx == 1` 時，`o_ptp_val` 拉高一拍。

#### 下游停滯時丟棄（[L157–L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L157-L193)）

| 訊號 | 行為 |
|---|---|
| `tready_cnt` | 暫存級 `u_arb_axis_reg` 的 ready（`w_arb_axis_tready`）為 0 時每拍加 1，數到全 1 後停住；ready 為 1 時清 0。寬度 16 位（`SIMULATION` 時 12 位）。 |
| `drop_pkt` | `tready_cnt` 為全 1 時下一拍為 1。 |
| `arb_axis_tready` | `drop_pkt` 為 1 時強制為 1：仲裁器輸出持續被接受，但資料不進暫存級，等於丟棄。 |
| `sop` / `sop_r` | 追蹤輸出端是否在封包第一拍；`sop_r` 是延一拍的版本，供 64 位元資料寬度的 Delay_Req 偵測使用。 |
| `o_pkt_inc` | 暫存級接受一個封包的最後一拍時拉高一拍（送出封包計數）。 |

#### 輸出

仲裁輸出經 `u_arb_axis_reg` 暫存，來源索引一起帶著（`arb_pipe[0]`）。之後依 `VLAN_DISABLE` 直接輸出或插入 VLAN tag（見模組頁「條件分支」）；`o_del_req_val` 依資料寬度從輸出資料判斷 PTP Delay_Req。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_reg_map` | `ctrl_reg` |
| → | `其他（輸出埠）` | `o_pkt_inc`、`o_ptp_val` |
| → | `u_reg_map` | `stat_reg` |

### 原始碼

**宣告**

```systemverilog
L54   logic [31:0] ctrl_reg [eth_pkt_nctrl];
L55   logic [31:0] stat_reg [eth_pkt_nstat];
L82   logic              arb_axis_tvalid;
L83   logic              arb_axis_tlast;
L84   logic [W_DATA-1:0] arb_axis_tdata;
L85   logic [W_KEEP-1:0] arb_axis_tkeep;
L86   logic [W_USER-1:0] arb_axis_tuser;
L87   logic              arb_axis_tready;
L90   logic [2       :0] arb_idx;
L91   logic [2:0]        arb_pipe [4:0];
L92   logic [2:0]        arb_pipe_r;
L93   logic [2:0]        out_idx;
L95   logic              data0_tlast_r;
L96   logic [N_INPT-1:0] i_axis_tvalid_mux;
L97   logic [N_INPT-1:0] data_cmd_arb_tready;
L135  logic ptp_val;
L160  logic sop;
L161  logic sop_r;
L162  logic drop_pkt;
L164    logic [11:0] tready_cnt;
L166    logic [15:0] tready_cnt;
L168  logic w_arb_axis_tready;
L211  logic              reg_axis_tvalid;
L212  logic              reg_axis_tlast;
L213  logic [W_DATA-1:0] reg_axis_tdata;
L214  logic [W_KEEP-1:0] reg_axis_tkeep;
L215  logic [W_USER-1:0] reg_axis_tuser;
L216  logic              reg_axis_tready;
L241    logic              ins_axis_tvalid;
L242    logic              ins_axis_tlast;
L243    logic [W_DATA-1:0] ins_axis_tdata;
L244    logic [W_KEEP-1:0] ins_axis_tkeep;
L245    logic              ins_axis_tready;
L246    logic       [31:0] vlan_tag;
L247    logic       [31:0] vlan_tag_be;
L248    logic              ins_vlan;
L299  logic is_ptp_del_req;
L318    logic [31:0] fv_axis_inp_byt_cnt       [N_INPT];
L319    logic [31:0] fv_axis_inp_byt_cnt_nxt   [N_INPT];
L350    logic [31:0] fv_axis_out_byt_cnt;
L351    logic [31:0] fv_axis_out_byt_cnt_nxt;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv)）

```systemverilog
L57   assign stat_reg[eth_pkt_stat-stat_ofst] = '{default:0};

L99   always_ff @(posedge i_pclk) begin
L100    if (i_prst) begin
L101      data0_tlast_r <= 1'b0;
L102    end
L103    else begin
L104      data0_tlast_r <= i_axis_tvalid[0] && i_axis_tlast[0] && data_cmd_arb_tready[0] && !data0_tlast_r;
L105    end
L106  end

L108  assign i_axis_tvalid_mux = {i_axis_tvalid[N_INPT-1:1], i_axis_tvalid[0] & ~data0_tlast_r};

L109  assign o_axis_tready     = {data_cmd_arb_tready[N_INPT-1:1], data_cmd_arb_tready[0] & ~data0_tlast_r};

L136  always_ff @(posedge i_pclk) begin
L137    if (i_prst) begin
L138      ptp_val <= 1'b0;
L139    end
L140    else begin
L141      if (arb_axis_tvalid && arb_axis_tready && arb_axis_tlast && arb_idx == 3'd1) begin
L142        ptp_val <= 1'b1;
L143      end
L144      else begin
L145        ptp_val <= 1'b0;
L146      end
L147    end
L148  end

L150  assign o_ptp_val = ptp_val;

L169  always_ff @(posedge i_pclk) begin
L170    if (i_prst) begin
L171      sop         <= '1;
L172      tready_cnt  <= '0;
L173      drop_pkt    <= '0;
L174      sop_r       <= '0;
L175    end
L176    else begin
L177      if (sop) begin
L178        sop         <= !(o_axis_tvalid && !o_axis_tlast && i_axis_tready);
L179      end
L180      else begin
L181        sop         <= (o_axis_tvalid && o_axis_tlast && i_axis_tready);
L182      end
L183      sop_r    <= sop;
L184      drop_pkt <= (tready_cnt == '1);
L185      if (!w_arb_axis_tready) begin  // If tready hasn't been seen for some duration
L186        if (tready_cnt == '1) begin
L187          tready_cnt  <= '1;
L188        end
L189        else begin
L190          tready_cnt  <= tready_cnt + 1;
L191        end
L192      end
L193      else begin
L194        tready_cnt <= '0;
L195      end
L196    end
L197  end

L200  assign arb_axis_tready = drop_pkt ? '1 : w_arb_axis_tready;

L202  always_ff @(posedge i_pclk) begin
L203    if (i_prst) begin
L204      o_pkt_inc <= '0;
L205    end
L206    else begin
L207      o_pkt_inc <= (w_arb_axis_tready && arb_axis_tvalid && arb_axis_tlast);
L208    end
L209  end

L232    assign o_axis_tvalid   = reg_axis_tvalid;

L233    assign o_axis_tlast    = reg_axis_tlast;

L234    assign o_axis_tdata    = reg_axis_tdata;

L235    assign o_axis_tkeep    = reg_axis_tkeep;

L236    assign o_axis_tuser    = reg_axis_tuser;

L237    assign reg_axis_tready = i_axis_tready;

L238    assign out_idx         = arb_pipe[0];

L250    assign vlan_tag[31:16] = 16'h8100;

L251    assign vlan_tag[15:0]  = reg_axis_tuser[15:0];

L252    assign ins_vlan        = reg_axis_tuser[16];

L255      assign vlan_tag_be[j*8+:8] = vlan_tag[(4-1-j)*8+:8];

L294  assign o_axis_tuser = '0;

L295  assign out_idx = arb_pipe_r;

L302      assign is_ptp_del_req = (o_axis_tdata[32+:16] == PTP_ETH_TYPE) && (o_axis_tdata[48+:4] == PTP_DEL_REQ_TYPE);

L303      assign o_del_req_val = (out_idx == 'd4) && o_axis_tvalid && i_axis_tready && sop_r && is_ptp_del_req;

L306      assign is_ptp_del_req = (o_axis_tdata[(12*8)+:16] == PTP_ETH_TYPE) && (o_axis_tdata[(14*8)+:4] == PTP_DEL_REQ_TYPE);

L307      assign o_del_req_val = (out_idx == 'd4) && o_axis_tvalid && i_axis_tready && sop && is_ptp_del_req;

L310      assign is_ptp_del_req = 1'b0;

L311      assign o_del_req_val = 1'b0;
```

行號連結：[L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L57-L57)、[L99](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L99-L106)、[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L108-L108)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L109-L109)、[L136](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L136-L148)、[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L150-L150)、[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L169-L197)、[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L200-L200)、[L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L202-L209)、[L232](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L232-L232)、[L233](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L233-L233)、[L234](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L234-L234)、[L235](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L235-L235)、[L236](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L236-L236)、[L237](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L237-L237)、[L238](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L238-L238)、[L250](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L250-L250)、[L251](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L251-L251)、[L252](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L252-L252)、[L255](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L255-L255)、[L294](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L294-L294)、[L295](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L295-L295)、[L302](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L302-L302)、[L303](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L303-L303)、[L306](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L306-L306)、[L307](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L307-L307)、[L310](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L310-L310)、[L311](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L311-L311)

</details>
