# `dpll`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`dpll`](dpll.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`dpll`](dpll.md)。

## 概要

數位 PLL 的迴路濾波器（PI 控制器）。輸入是相位誤差 `i_pd`；比例路徑把誤差算術右移 `cfg_gain_1` 位（`g1_pd`），積分路徑右移 `cfg_gain_2` 位後累加到 `acc_g2_pd`。兩者相加成頻率調整量 `o_fa`（比例 + 積分），在 `i_pd_vld` 後兩拍輸出並拉 `o_fa_vld`。`cfg_gain_x_en` 為 0 時對應路徑輸出 0（關閉積分時累加器也被清 0）。增益是 2 的冪次，用移位實作，不需乘法器。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `cfg_gain_1`、`cfg_gain_1_en`、`cfg_gain_2`、`cfg_gain_2_en`、`i_pd`、`i_pd_vld` |
| → | `其他（輸出埠）` | `o_fa`、`o_fa_vld` |

### 原始碼

**宣告**

```systemverilog
L39   logic                   pd_vld;
L40   logic signed [W_FA-1:0] pd;
L50   logic                   g12_pd_vld;
L51   logic signed [W_FA-1:0] g1_pd;
L52   logic signed [W_FA-1:0] g2_pd;
L53   logic        [2     :0] g1_gain;
L54   logic        [2     :0] g2_gain;
L55   logic                   g1_en;
L56   logic                   g2_en;
L80   logic                   g12_pd_vld_q;
L81   logic signed [W_FA-1:0] acc_g2_pd;
L82   logic        [W_FA-1:0] g1_pd_q;
L83   logic                   fa_vld;
L84   logic signed [W_FA-1:0] fa;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv)）

```systemverilog
L42   assign pd_vld = i_pd_vld;

L43   assign pd     = i_pd;

L58   assign g1_gain = cfg_gain_1[2:0];

L59   assign g2_gain = cfg_gain_2[2:0];

L60   assign g1_en   = cfg_gain_1_en;

L61   assign g2_en   = cfg_gain_2_en;

L63   always_ff @(posedge i_clk) begin
L64     if (i_rst) begin
L65       g12_pd_vld <= '0;
L66       g1_pd      <= '0;
L67       g2_pd      <= '0;
L68     end
L69     else begin
L70       g12_pd_vld <= pd_vld;
L71       if (pd_vld) begin
L72         // Gain (shift or multiply
L73         g1_pd <= signed'(pd >>> unsigned'(g1_gain));
L74         g2_pd <= signed'(pd >>> unsigned'(g2_gain));
L75       end
L76     end
L77   end

L86   always_ff @(posedge i_clk) begin
L87     if (i_rst) begin
L88       g12_pd_vld_q <= '0;
L89       g1_pd_q      <= '0;
L90       acc_g2_pd    <= '0;
L91       fa_vld       <= '0;
L92       fa           <= '0;
L93     end
L94     else begin
L95       g12_pd_vld_q <= g12_pd_vld;
L96       acc_g2_pd    <= acc_g2_pd;
L97       if (g12_pd_vld) begin
L98         g1_pd_q    <= g1_en ? g1_pd                      : '0;
L99         acc_g2_pd  <= g2_en ? signed'(acc_g2_pd + g2_pd) : '0;
L100      end
L101  
L102      fa_vld       <= g12_pd_vld_q;
L103      if (g12_pd_vld_q) begin
L104        fa         <= signed'(acc_g2_pd + g1_pd_q);
L105      end
L106    end
L107  end

L109  assign o_fa_vld = fa_vld;

L110  assign o_fa     = fa;
```

行號連結：[L42](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L42-L42)、[L43](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L43-L43)、[L58](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L58-L58)、[L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L59-L59)、[L60](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L60-L60)、[L61](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L61-L61)、[L63](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L63-L77)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L86-L107)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L109-L109)、[L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/dpll.sv#L110-L110)

</details>
