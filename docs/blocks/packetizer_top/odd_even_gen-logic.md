# `odd_even_gen`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › [`packetizer`](packetizer.md) › [`odd_even_gen`](odd_even_gen.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`odd_even_gen`](odd_even_gen.md)。

## 概要

只有兩行接線：把輸入的 `sel`（目前是奇數還是偶數行）與 `bypass` 放進延遲管線的第 0 級（`selq[0]`、`bq[0]`），後面的級數在 generate 迴圈裡逐拍往後推，讓這兩個控制訊號與資料的管線延遲對齊。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `bypass`、`sel` |

### 原始碼

**宣告**

```systemverilog
L34   logic [D_WIDTH-1:0]      d [SORT_DEPTH-1:0];
L35   logic [D_WIDTH-1:0]      dq [SORT_DEPTH-1+1:0];
L36   logic [SEL_WIDTH-1:0]    selq [SORT_DEPTH+1:0];
L37   logic [SORT_DEPTH-1+1:0] bq;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv)）

```systemverilog
L39   always_comb begin
L40     n = 0;
L41     m = 0;  // Stage
L42     for (p=1;p<SORT_WIDTH;p=p+p) begin
L43       for (k=p;k>0;k=k>>1) begin
L44         d[m] = dq[m];
L45         for (j=0;j<k;j=j+1) begin
L46           for (i=k%p;(i+k)<SORT_WIDTH;i=i+k+k) begin
L47             if ((i + j)/(p + p) == (i + j + k)/(p + p)) begin
L48               // Swap, increment select index
L49               for (r=0;r<RESOLUTION;r=r+1) begin
L50                 x = (i+j+k)*(RESOLUTION)+r;
L51                 y = (i+j)*(RESOLUTION)+r;
L52                 {d[m][y],d[m][x]} = (selq[m][n]&!bq[m]) ? {dq[m][x],dq[m][y]} : {dq[m][y],dq[m][x]};
L53               end
L54               n = n+1;
L55             end
L56           end
L57         end
L58         m=m+1;  // Increment stage count
L59       end
L60     end
L61   end

L68       always_ff @(posedge clk) begin
L69         dq[q+1]   <= d[q];
L70         bq[q+1]   <= bq[q];
L71         selq[q+1] <= selq[q];
L72       end

L75       assign dq[q+1]   = d[q];

L76       assign bq[q+1]   = bq[q];

L77       assign selq[q+1] = selq[q];

L83   assign selq[0]  = sel;

L84   assign dq[0]    = din;

L85   assign bq[0]    = bypass;

L86   assign dout     = (SORT_DEPTH == 1) ? dq[SORT_DEPTH] : d[SORT_DEPTH-1];
```

行號連結：[L39](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L39-L61)、[L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L68-L72)、[L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L75-L75)、[L76](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L76-L76)、[L77](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L77-L77)、[L83](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L83-L83)、[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L84-L84)、[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L85-L85)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L86-L86)

</details>
