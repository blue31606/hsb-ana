# `reg_cdc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › [`reg_cdc`](reg_cdc.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`reg_cdc`](reg_cdc.md)。

## 概要

多 bit 暫存器值的握手式跨時脈。A 端：`i_a_val` 時把值鎖進 `a_reg_q`；`a_val_qq` 在偵測到新請求（`a_val_q` 上升）時拉起並保持，直到 B 端回來的 ack（`b2a_ack` 經兩級同步）才放開，同時把值固定在 `a_reg_qq`。B 端把 `a_val_qq` 同步三級，看到它時取 `a_reg_qq`（此時已穩定）輸出到 `o_b_reg`，並以 `o_b_val` 通知。值在握手期間不變，所以多 bit 不會被拆開取樣；代價是兩次更新之間至少要隔一次完整往返。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_a_reg`、`i_a_val` |
| → | `其他（輸出埠）` | `o_b_reg`、`o_b_val` |

### 原始碼

**宣告**

```systemverilog
L36   logic             a_val_q;
L37   logic             a_val_qq;
L38   logic [NBITS-1:0] a_reg_q;
L39   logic [NBITS-1:0] a_reg_qq;
L40   logic             b2a_ack;
L41   logic [1      :0] b2a_ack_sync;
L68   logic [2      :0] a2b_val_sync;
L69   logic [NBITS-1:0] a2b_reg_sync;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv)）

```systemverilog
L43   always_ff @(posedge i_a_clk) begin
L44     if (i_a_rst) begin
L45       a_val_q      <= '0;
L46       a_val_qq     <= '0;
L47       b2a_ack_sync <= '0;
L48       a_reg_q      <= '0;
L49       a_reg_qq     <= '0;
L50     end
L51     else begin
L52       a_val_q      <= i_a_val;
L53       a_val_qq     <= (a_val_q | a_val_qq) & ~b2a_ack_sync[1];
L54       b2a_ack_sync <= {b2a_ack_sync[0], b2a_ack};
L55       if (i_a_val) begin
L56         a_reg_q      <= i_a_reg;
L57       end
L58       if (a_val_q && !a_val_qq) begin
L59         a_reg_qq   <= a_reg_q;
L60       end
L61     end
L62   end

L71   always_ff @(posedge i_b_clk) begin
L72     if (i_b_rst) begin
L73       a2b_val_sync   <= '0;
L74       a2b_reg_sync   <= REG_RST_VALUE;
L75       b2a_ack        <= '0;
L76     end
L77     else begin
L78       a2b_val_sync   <= {a2b_val_sync[1:0], a_val_qq};
L79       if (a2b_val_sync[1] && !a2b_val_sync[2]) begin
L80         a2b_reg_sync <= a_reg_qq;
L81       end
L82       b2a_ack        <= a2b_val_sync[1];
L83     end
L84   end

L86   assign o_b_val = a2b_val_sync[2];

L87   assign o_b_reg = a2b_reg_sync;
```

行號連結：[L43](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv#L43-L62)、[L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv#L71-L84)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv#L86-L86)、[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv#L87-L87)

</details>
