# `s_apb_reg`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`s_apb_reg`](s_apb_reg.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](s_apb_reg-logic.svg)](s_apb_reg-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `u_ctrl_cdc` | `reg_ctrl`、`reg_wdval` |

## 宣告

```systemverilog
L46   logic [W_DATA-1:0] reg_ctrl [N_CTRL];
L81   logic reg_wdval;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv)）：

```systemverilog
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

L160        assign o_ctrl[i] = reg_ctrl[i];

L162        always_ff @(posedge i_pclk) begin
L163          if (i_prst) begin
L164            reg_ctrl_q[i] <= RST_VAL[i*32+:32];
L165          end else begin
L166            reg_ctrl_q[i] <= reg_ctrl[i];
L167          end
L168        end
```

行號連結：[L83](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L83-L99)、[L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L160-L160)、[L162](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L162-L168)
