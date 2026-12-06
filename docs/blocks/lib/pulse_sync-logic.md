# `pulse_sync`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`pulse_sync`](pulse_sync.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`pulse_sync`](pulse_sync.md)。

## 概要

單拍脈衝跨時脈（toggle 式）：來源端每收到一個 `i_src_pulse` 就把 `src_pulse_reg` 翻轉一次；這個電位經同步器到目的端成 `dst_pulse_sync`，目的端再與前一拍比較（XOR），每次翻轉就產生一拍 `o_dst_pulse`。兩端都要等 `u_cdc_reset_handshake` 回報 init_done 才開始動作，避免 reset 放開時的雜訊被當成脈衝。兩個脈衝間隔太近（小於同步延遲）會合併或遺失。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_cdc_reset_handshake` | `dst_init_done`、`src_init_done` |
| ← | `src_pulse_to_dst_sync` | `dst_pulse_sync` |
| ← | `其他（輸入埠）` | `i_src_pulse` |
| → | `其他（輸出埠）` | `o_dst_pulse` |
| → | `src_pulse_to_dst_sync` | `src_pulse_reg` |

### 原始碼

**宣告**

```systemverilog
L30   logic   src_init_done;
L31   logic   dst_init_done;
L33   logic   src_pulse_reg;
L34   logic   dst_pulse_sync;
L35   logic   dst_pulse_sync_reg;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv)）

```systemverilog
L54   always_ff @(posedge src_clk) begin
L55     if (src_rst) begin
L56       src_pulse_reg             <= 1'b0;
L57     end
L58     else begin
L59       if (!src_init_done) begin
L60         src_pulse_reg           <= 1'b0;
L61       end
L62       else begin
L63         src_pulse_reg           <= i_src_pulse ^ src_pulse_reg;
L64       end
L65     end
L66   end

L84   always_ff @(posedge dst_clk) begin
L85     if (dst_rst) begin
L86       dst_pulse_sync_reg        <= 1'b0;
L87       o_dst_pulse               <= 1'b0;
L88     end
L89     else begin
L90       dst_pulse_sync_reg        <= dst_pulse_sync;
L91       if (dst_init_done) begin
L92         o_dst_pulse             <= dst_pulse_sync_reg ^ dst_pulse_sync;
L93       end
L94       else begin
L95         o_dst_pulse             <= 1'b0;
L96       end
L97     end
L98   end
```

行號連結：[L54](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L54-L66)、[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L84-L98)

</details>
