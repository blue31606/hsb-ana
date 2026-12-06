# `reset_sync`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`reset_gen`](../reset_gen/README.md) › [`reset_sync`](reset_sync.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`reset_sync`](reset_sync.md)。

## 概要

非同步 assert、同步 deassert 的 reset 同步器：`i_arst_n` 一拉低，所有級立刻進 reset；放開後 `i_srst | ~i_locked`（軟體 reset 或 PLL 尚未鎖定）經 `aasr_rst` → `aasr_rst_q` 兩級，對齊 `i_clk` 才放開 `o_arst_n`。PLL 失鎖時也會重新進 reset。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_arst_n`、`i_locked` |
| → | `其他（輸出埠）` | `o_arst_n` |

### 原始碼

**宣告**

```systemverilog
L27   logic aasr_rst;   // async applied sync released active high reset
L28   logic aasr_rst_q; // async applied sync released active high reset
L29   logic arst;
L30   logic arst_n;
L50   reg [1:0] srst   = '1;
L51   reg [1:0] srst_n = '0;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv)）

```systemverilog
L32   always_ff @(posedge i_clk or negedge i_arst_n) begin
L33     if (!i_arst_n) begin
L34       aasr_rst   <=  1;
L35       aasr_rst_q <=  1;
L36       arst       <=  1;
L37       arst_n     <=  0;
L38     end
L39     else begin
L40       aasr_rst   <=  i_srst | ~i_locked;
L41       aasr_rst_q <=  aasr_rst;
L42       arst       <=  aasr_rst_q;
L43       arst_n     <= ~aasr_rst_q;
L44     end
L45   end

L47   assign o_arst   = arst;

L48   assign o_arst_n = arst_n;

L53   always @ (posedge i_clk) begin
L54     srst   <= {srst  [0],  aasr_rst_q};
L55     srst_n <= {srst_n[0], ~aasr_rst_q};
L56   end

L58   assign o_srst   = srst  [1];

L59   assign o_srst_n = srst_n[1];
```

行號連結：[L32](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv#L32-L45)、[L47](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv#L47-L47)、[L48](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv#L48-L48)、[L53](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv#L53-L56)、[L58](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv#L58-L58)、[L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv#L59-L59)

</details>
