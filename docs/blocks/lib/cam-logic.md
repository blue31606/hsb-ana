# `cam`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › [`cam`](cam.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`cam`](cam.md)。

## 概要

小型 CAM（內容定址記憶體）。查詢是組合邏輯：逐一比對每個有效項目（`VALID_IDX` 位元為 1）的 key 與 `i_key`，命中就給出 `match_val` 與項目編號 `match_idx`（多個命中時取最後一個）；結果打一拍後輸出成 `o_data_val` 與 `o_data`。寫入（`i_wr`）也打一拍：若找得到空位（`empty_val`）且 key 不存在（`!match_val_reg`），把 `{valid, data, key}` 寫進空位；key 已存在就不寫（不更新）。`i_del` 且命中時把該項目清 0。容量由 `DEPTH` 決定，滿了之後新的 key 不會被寫入。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_data`、`i_del`、`i_key`、`i_wr` |
| → | `其他（輸出埠）` | `o_data`、`o_data_val` |

### 原始碼

**宣告**

```systemverilog
L38   logic [RAM_W_DATA-1:0] ram [DEPTH];
L39   logic [W_ADDR-1:0]     match_idx;
L40   logic                  match_val;
L41   logic [W_ADDR-1:0]     match_idx_reg;
L42   logic                  match_val_reg;
L43   logic                  wr_reg;
L45   logic [W_ADDR-1:0]     empty_idx;
L46   logic                  empty_val;
L47   logic [W_ADDR-1:0]     empty_idx_reg;
L48   logic                  empty_val_reg;
L50   logic [W_DATA-1:0]     data_reg;
L51   logic [W_KEY-1:0]      key_reg;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv)）

```systemverilog
L54   always_comb begin
L55     match_val = 0;
L56     match_idx = 0;
L57     for (i=0;i<DEPTH;i=i+1) begin
L58       if (ram[i][VALID_IDX] && (ram[i][0+:W_KEY] == i_key )) begin
L59         match_val = 1;
L60         match_idx = i;
L61       end
L62     end
L63   end

L65   assign o_data = ram[match_idx_reg][W_KEY+:W_DATA];

L66   assign o_data_val = match_val_reg;

L68   always_comb begin
L69     empty_val = 0;
L70     empty_idx = 0;
L71     for (j=0;j<DEPTH;j=j+1) begin
L72       if (!ram[j][VALID_IDX]) begin
L73         empty_val = 1;
L74         empty_idx = j;
L75       end
L76     end
L77   end

L79   always_ff @(posedge i_clk) begin
L80   if (i_rst) begin
L81     match_val_reg     <= 0;
L82     match_idx_reg     <= 0;
L83     empty_val_reg     <= 0;
L84     empty_idx_reg     <= 0;
L85     wr_reg            <= 0;
L86     data_reg          <= 0;
L87     key_reg           <= 0;
L88   end
L89   else begin
L90     match_val_reg     <= match_val;
L91     match_idx_reg     <= match_idx;
L92     empty_val_reg     <= empty_val;
L93     empty_idx_reg     <= empty_idx;
L94     wr_reg            <= i_wr;
L95     data_reg          <= i_data;
L96     key_reg           <= i_key;
L97   end
L98   end

L100  always_ff @(posedge i_clk) begin
L101  if (i_rst) begin
L102    ram <= '{default:0};
L103  end
L104  else begin
L105    if (wr_reg && empty_val && !match_val_reg) begin
L106      ram[empty_idx] <= {1'b1,data_reg,key_reg};
L107    end
L108    else if (i_del && match_val_reg) begin
L109      ram[match_idx_reg] <= '0;
L110    end
L111  end
L112  end
```

行號連結：[L54](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L54-L63)、[L65](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L65-L65)、[L66](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L66-L66)、[L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L68-L77)、[L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L79-L98)、[L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cam.sv#L100-L112)

</details>
