# `ptp_ingress`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`ptp_ingress`](ptp_ingress.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](ptp_ingress-logic.svg)](ptp_ingress-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `axis_to_ptp` | `axis_busy`、`ptp_ingress_data` |
| ← | `ptp_axis_reg` | `ptp_axis_reg_tuser` |
| → | `o_inp_axis_*（輸出埠）` | `o_inp_axis_tuser` |
| → | `其他（輸出埠）` | `o_ptp_ingress_data` |
| → | `axis_to_ptp` | `ptp_done` |

## 宣告

```systemverilog
L75   logic [            W_USER-1:0] ptp_axis_reg_tuser;
L79   logic                          axis_busy;
L80   logic [ PTP_INGRESS_WIDTH-1:0] ptp_ingress_data;
L83   logic                          ptp_done;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv)）：

```systemverilog
L175  always_comb begin
L176    for (int i=0; i<PTP_INGRESS_WIDTH/8; i++) begin
L177      ptp_ingress_byte [i] = ptp_ingress_data[(i*8)+:8];
L178    end
L179  end

L181  assign o_ptp_ingress_data = ptp_ingress_byte;

L183  assign ptp_done   = 1'b1;

L187  always_ff @(posedge i_pclk) begin
L188    if (i_prst) begin
L189      axis_tuser <= 'd0;
L190    end
L191    else begin
L192      if (ptp_ingress_vld) begin
L193        axis_tuser <= ptp_axis_reg_tuser;
L194      end
L195    end
L196  end

L198  assign o_inp_axis_tuser = axis_tuser;
```

行號連結：[L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L175-L179)、[L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L181-L181)、[L183](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L183-L183)、[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L187-L196)、[L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L198-L198)
