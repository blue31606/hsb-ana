# `apb_intc_top`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`apb_intc_top`](apb_intc_top.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](apb_intc_top-logic.svg)](apb_intc_top-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_apb_prdata`、`i_apb_pready`、`i_apb_pserr` |
| → | `u_apb_switch` | `apb_timeout` |
| → | `u_apb_switch_int` | `apb_timeout` |
| → | `u_apb_switch_peri` | `apb_timeout` |
| → | `u_apb_switch_roce` | `apb_timeout` |
| → | `u_apb_switch_glb` | `apb_timeout` |
| → | `u_apb_switch_sensor_txrx` | `apb_timeout` |
| → | `u_apb_switch_sensor_rx_ch` | `apb_timeout` |
| → | `u_apb_switch_sensor_rx` | `apb_timeout` |
| → | `u_apb_switch_sensor_tx_ch` | `apb_timeout` |
| → | `u_apb_switch_sensor_tx` | `apb_timeout` |
| → | `u_apb_switch_host_ch` | `apb_timeout` |
| → | `u_apb_switch_host` | `apb_timeout` |
| → | `其他（輸出埠）` | `o_apb_psel` |

## 宣告

```systemverilog
L87   logic                apb_timeout;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv)）：

```systemverilog
L89   assign apb_timeout = err_wd_cnt[8];

L91   always_ff @(posedge i_aclk) begin
L92     if (i_arst) begin
L93       err_wd_cnt <= '0;
L94     end
L95     else begin
L96       // Error timer
L97       err_wd_cnt <= '0;
L98       if (m2s_penable && !apb_timeout) begin
L99         err_wd_cnt <= err_wd_cnt + 1'b1;
L100      end
L101    end
L102  end

L463  always_comb begin
L464    for (int i=0; i<N_EXT_APB; i++) begin
L465      apb_psel   [i]        = apb_m2s_ext [i].psel;
L466      apb_s2m_ext[i].pready = i_apb_pready[i];
L467      apb_s2m_ext[i].prdata = i_apb_prdata[i];
L468      apb_s2m_ext[i].pserr  = i_apb_pserr [i];
L469    end
L470  end

L472  assign o_apb_psel    = apb_psel;

L479    assign o_apb_psel    = '0;
```

行號連結：[L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L89-L89)、[L91](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L91-L102)、[L463](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L463-L470)、[L472](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L472-L472)、[L479](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L479-L479)
