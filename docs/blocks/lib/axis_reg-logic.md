# `axis_reg`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_reg`](axis_reg.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_reg`](axis_reg.md)。

## 概要

AXI-Stream 暫存級，`SKID` 參數決定是否帶 skid buffer。`load`（下游 ready 或輸出暫存器是空的）時把輸入載入輸出暫存器 `r_axis_*`；下游不 ready 而上游又送來一拍時，若有 skid，就把這一拍存進 `sr_axis_*`、`skid` 設 1、對上游的 ready 拉低；之後一能載入就先送 skid 裡的那拍。如此 ready 在上下游間也被打斷一拍，時序路徑不會穿過整條管線，又不丟資料。細節圖見 [skid buffer](../lib/axis_reg-skid.md)。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata`、`i_axis_rx_tvalid` |
| → | `o_axis_tx_*（輸出埠）` | `o_axis_tx_tdata`、`o_axis_tx_tvalid` |

### 原始碼

**宣告**

```systemverilog
L33   logic                 r_axis_tvalid;
L34   logic   [DWIDTH-1:0]  r_axis_tdata;
L36   logic                 sr_axis_tvalid;
L37   logic   [DWIDTH-1:0]  sr_axis_tdata;
L39   logic                 r_axis_ready;
L41   logic                 load;
L42   logic                 skid;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv)）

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

L98   assign load  = (!r_axis_tvalid || i_axis_tx_tready);

L100  assign o_axis_tx_tvalid = r_axis_tvalid;

L101  assign o_axis_tx_tdata  = r_axis_tdata;

L102  assign o_axis_rx_tready = (SKID) ? (r_axis_ready) : load;
```

行號連結：[L48](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L48-L76)、[L81](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L81-L95)、[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L98-L98)、[L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L100-L100)、[L101](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L101-L101)、[L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv#L102-L102)

</details>
