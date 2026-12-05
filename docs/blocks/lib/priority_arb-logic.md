# `priority_arb`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › [`priority_arb`](priority_arb.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

固定優先權仲裁加上鎖定：`out` 是 `req` 的 find-first（最低位優先）。上一拍的授權 `gnt_d1` 若仍在請求，或 `STICKY_EN` 時匯流排不是 idle，就鎖住沿用 `gnt_d1`；不鎖且非 idle 時輸出 0（等目前封包結束）；idle 時才給新的最高優先請求。換句話說：封包進行中不換人，封包之間才重新比優先權。

[![本層邏輯](priority_arb-logic.svg)](priority_arb-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `idle`、`req` |
| → | `其他（輸出埠）` | `gnt` |

## 宣告

```systemverilog
L33   logic [WIDTH-1:0] gnt_d1;   // grant vector from last cycle.
L35   logic [WIDTH-1:0] in;
L36   logic [WIDTH-1:0] out;
L47   logic             lock;   // set if the granted request from last cycle is still asserted
```

## 原始碼

本模組全部的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv)）：

```systemverilog
L38   always_ff @(posedge clk) begin
L39     if (rst) begin
L40       gnt_d1   <= '0;
L41     end
L42     else begin
L43       gnt_d1   <= gnt;
L44     end
L45   end

L49   always_comb begin : comb_gnt
L50     lock = ((|(gnt_d1 & req)) || (STICKY_EN && !idle));
L51     gnt  = lock          ? gnt_d1                  : // Is still asserted or no new grant for Idle
L52            !idle         ? '0                      : // Is not still asserted and is not idle
L53                            out                     ; // Find first index
L54   end

L60       assign out[i] = (in[i] && (in[i-1:0] == '0));

L62     assign out[0] = in[0];

L63     assign in = (req);
```

行號連結：[L38](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv#L38-L45)、[L49](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv#L49-L54)、[L60](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv#L60-L60)、[L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv#L62-L62)、[L63](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv#L63-L63)
