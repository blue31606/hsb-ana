# `axis_reg`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_reg`](axis_reg.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](axis_reg-logic.svg)](axis_reg-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata`、`i_axis_rx_tvalid` |
| → | `o_axis_tx_*（輸出埠）` | `o_axis_tx_tdata`、`o_axis_tx_tvalid` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv)）：

```systemverilog
L48   always_ff @(posedge clk) begin
L49     if (rst) begin
L50       r_axis_tvalid  <= '0;
L51       r_axis_ready   <= '1;
L52       sr_axis_tvalid <= '0;
L53       skid           <= '0;
L54     end
L55     else begin
L56       if (skid && SKID) begin
L57         if (load) begin
L58           r_axis_tvalid <= sr_axis_tvalid;
L59           r_axis_ready  <= 1'b1;
L60           skid          <= 1'b0;
L61         end
L62       end
L63       else begin
L64         if (load) begin
L65           r_axis_tvalid <= i_axis_rx_tvalid;
L66           r_axis_ready  <= 1'b1;
L67           skid          <= 1'b0;
L68         end
L69         else begin
L70           sr_axis_tvalid <= i_axis_rx_tvalid;
L71           r_axis_ready   <= !i_axis_rx_tvalid;
L72           skid           <= i_axis_rx_tvalid;
L73         end
L74       end
L75     end
L76   end

L81   always_ff @(posedge clk) begin
L82     if (skid && SKID) begin
L83       if (load) begin
L84         r_axis_tdata  <= sr_axis_tdata;
L85       end
L86     end
L87     else begin
L88       if (load) begin
L89         r_axis_tdata  <= i_axis_rx_tdata;
L90       end
L91       else begin
L92         sr_axis_tdata  <= i_axis_rx_tdata;
L93       end
L94     end
L95   end

L100  assign o_axis_tx_tvalid = r_axis_tvalid;

L101  assign o_axis_tx_tdata  = r_axis_tdata;
```

行號連結：[L48](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L48-L76)、[L81](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L81-L95)、[L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L100-L100)、[L101](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L101-L101)
