# `eth_pkt`：DP 間隔・MAC 逾時・統計

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](README.md) › **DP 間隔・MAC 逾時・統計**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

Data Plane 封包間隔控制、MAC 逾時偵測與統計計數。

[![DP 間隔・MAC 逾時・統計](eth_pkt-logic.svg)](eth_pkt-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_reg_map` | `ctrl_reg` |
| → | `其他（輸出埠）` | `o_pkt_inc`、`o_ptp_val` |
| → | `u_reg_map` | `stat_reg` |

## 宣告

```systemverilog
L54   logic [31:0] ctrl_reg [eth_pkt_nctrl];
L55   logic [31:0] stat_reg [eth_pkt_nstat];
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv)）：

```systemverilog
L57   assign stat_reg[eth_pkt_stat-stat_ofst] = '{default:0};

L150  assign o_ptp_val = ptp_val;

L202  always_ff @(posedge i_pclk) begin
L203    if (i_prst) begin
L204      o_pkt_inc <= '0;
L205    end
L206    else begin
L207      o_pkt_inc <= (w_arb_axis_tready && arb_axis_tvalid && arb_axis_tlast);
L208    end
L209  end
```

行號連結：[L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L57-L57)、[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L150-L150)、[L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L202-L209)
