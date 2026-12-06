# `s_apb_reg`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`s_apb_reg`](s_apb_reg.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`s_apb_reg`](s_apb_reg.md)。

## 概要

APB 控制暫存器本體：在 APB 時脈（`i_aclk`）下，寫入且位址合法（`!reg_addrerr`）時把 `reg_wdata` 寫進 `reg_ctrl[reg_addr]`，同時 `reg_wdval` 拉一拍；reset 值來自參數 `RST_VAL` 的每 32 bit。`reg_ready` 在任何讀寫後一拍回應 APB。控制值再送到 `u_ctrl_cdc` 搬到使用端時脈（`i_pclk`）；同時脈設定下則直接用 `reg_ctrl_q` 打一拍輸出成 `o_ctrl`。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `u_ctrl_cdc` | `reg_ctrl`、`reg_wdval` |

### 原始碼

**宣告**

```systemverilog
L46   logic [W_DATA-1:0] reg_ctrl [N_CTRL];
L47   logic [W_DATA-1:0] reg_ctrl_q [N_CTRL];
L48   logic [W_DATA-1:0] reg_stat [N_STAT];
L49   logic [W_OFST-3:0] reg_addr;
L50   logic [W_OFST-3:0] reg_addr_new;
L51   logic [W_DATA-1:0] w_rdata;
L52   logic              reg_wren;
L53   logic [W_DATA-1:0] reg_wdata;
L54   logic              reg_rden;
L55   logic [W_DATA-1:0] reg_rdata;
L56   logic              reg_ready;
L57   logic              reg_err;
L58   logic              reg_addrerr;
L59   logic              reg_wr2ro;
L81   logic reg_wdval;
L130  logic reg_addr_ro;
L133  logic reg_addr_inside;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv)）

```systemverilog
L61   assign reg_addr_new = (reg_addr >= R_CTRL) ? (reg_addr - R_CTRL) : reg_addr;

L64   always_ff @(posedge i_aclk) begin
L65     if (i_arst) begin
L66       reg_addr  <= 0;
L67       reg_wren  <= 0;
L68       reg_wdata <= 0;
L69       reg_rden  <= 0;
L70     end
L71     else begin
L72       reg_wren    <= i_apb_m2s.psel & i_apb_m2s.penable &  i_apb_m2s.pwrite;
L73       reg_rden    <= i_apb_m2s.psel & i_apb_m2s.penable & !i_apb_m2s.pwrite;
L74       if (i_apb_m2s.psel) begin
L75         reg_addr  <= i_apb_m2s.paddr[W_OFST-1:2];
L76         reg_wdata <= i_apb_m2s.pwdata;
L77       end
L78     end
L79   end

L83   always_ff @(posedge i_aclk) begin
L84     if (i_arst) begin
L85       reg_ready  <= '0;
L86       reg_wdval  <= '0;
L87       for (int j = 0; j < N_CTRL; j++) begin
L88         reg_ctrl[j] <= RST_VAL[j*32+:32];
L89       end
L90       //reg_rdata  <= '0;
L91     end
L92     else begin
L93       reg_ready             <= reg_wren | reg_rden;
L94       reg_wdval             <= reg_wren & !reg_addrerr;
L95       if (reg_wren && !reg_addrerr) begin
L96         reg_ctrl[reg_addr]  <=  reg_wdata;
L97       end
L98     end
L99   end

L104  always @ (posedge i_aclk) begin
L105    if (i_arst) begin
L106      for (int j = 0; j < N_CTRL; j++) begin
L107        lut_mem[j] <= RST_VAL[j*32+:32];
L108      end
L109      w_rdata <= 'd0;
L110    end
L111    else begin
L112      if ((reg_wren && !reg_addrerr)) begin
L113        lut_mem[reg_addr] <= reg_wdata;
L114      end
L115      if (reg_rden) begin
L116        w_rdata     <= lut_mem[reg_addr];
L117      end
L118    end
L119  end

L121  assign reg_rdata = (!reg_rden         ) ? '0                     :
L122                     (reg_addrerr       ) ? 32'hBADADD12           :
L123                     (reg_addr >= R_CTRL) ? reg_stat[reg_addr_new] :
L124                                            w_rdata                ;

L131  assign reg_addr_ro = (reg_addr inside{[R_CTRL:N_STAT+R_CTRL-1]});

L134  assign reg_addr_inside = (reg_addr inside{[0:N_CTRL-1]}) || reg_addr_ro;

L136  assign reg_addrerr = (reg_wren || reg_rden) && !reg_addr_inside;

L137  assign reg_wr2ro   = reg_wren &&  reg_addr_ro;

L139  always_ff @(posedge i_aclk) begin
L140    if (i_arst) begin
L141      reg_err <= 0;
L142    end
L143    else begin
L144      reg_err <= reg_addrerr;
L145    end
L146  end

L148  assign o_apb_s2m.prdata  = reg_rdata;

L149  assign o_apb_s2m.pready  = reg_ready & i_apb_m2s.penable;

L150  assign o_apb_s2m.pserr   = reg_err   & i_apb_m2s.penable;

L160        assign o_ctrl[i] = reg_ctrl[i];

L162        always_ff @(posedge i_pclk) begin
L163          if (i_prst) begin
L164            reg_ctrl_q[i] <= RST_VAL[i*32+:32];
L165          end else begin
L166            reg_ctrl_q[i] <= reg_ctrl[i];
L167          end
L168        end

L170        assign o_ctrl[i] = reg_ctrl_q[i];

L193        assign reg_stat[i] = i_stat[i];

L195        always_ff @(posedge i_aclk) begin
L196          if (i_arst) begin
L197            reg_stat[i] <= '0;
L198          end else begin
L199            reg_stat[i] <= i_stat[i];
L200          end
L201        end
```

行號連結：[L61](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L61-L61)、[L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L64-L79)、[L83](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L83-L99)、[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L104-L119)、[L121](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L121-L124)、[L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L131-L131)、[L134](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L134-L134)、[L136](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L136-L136)、[L137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L137-L137)、[L139](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L139-L146)、[L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L148-L148)、[L149](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L149-L149)、[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L150-L150)、[L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L160-L160)、[L162](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L162-L168)、[L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L170-L170)、[L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L193-L193)、[L195](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L195-L201)

</details>
