# `packetizer_static`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › [`packetizer_static`](packetizer_static.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`packetizer_static`](packetizer_static.md)。

## 概要

固定樣式（static pattern）的 packetizer。`pattern_select` 經 `fixed_pattern_map()` 查表，得到該樣式的參數：需要的列數、每列是否讀取新輸入的 `pattern_ld_arr`、最大列號 `pattern_max_addr`、延遲 `pattern_latency`；樣式不在 `ENABLED_PATTERNS` 或查無此樣式時 `pattern_supported` 為 0。輸入資料在 `adv_pipe`（有資料且未被 stall，或處於 wait）時推進 `NUM_CYCLES` 級的歷史管線 `din_pipe`，`sort_dout` 依樣式從這些歷史拍中挑出位元組重新排列（bypass 時樣式 0 = 不排列）。`din_valid` / `din_tlast` / `pattern_cycle` 各延遲兩拍與排序結果對齊，`vp_ctrl` 標出這一拍要寫到哪個虛擬埠（第 0 個，或 `duplicate` 時全部）。與可程式版的差別：樣式寫死在 RTL，不用 RAM。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `din`、`din_bypass`、`din_stall`、`din_valid`、`din_wait`、`duplicate`、`pattern_cycle`、`pattern_select` |
| ← | `din_*（輸入埠）` | `din_tlast` |
| → | `u_vp` | `din_tlast_pipe`、`din_valid_pipe`、`sort_dout`、`vp_ctrl` |
| → | `其他（輸出埠）` | `pattern_latency`、`pattern_ld_arr`、`pattern_max_addr`、`pattern_supported` |

### 原始碼

**宣告**

```systemverilog
L68       logic [FIXED_PATTERN_MAP_WIDTH-1:0] map;
L88     logic [DIN_WIDTH-1:0] din_pipe [NUM_CYCLES-1:0];
L89     logic [FLAT_DIN_WIDTH-1:0] sorter_din;
L90     logic [DIN_WIDTH-1:0] sort_dout_nxt;
L91     logic [DIN_WIDTH-1:0] sort_dout;
L92     logic [1:0]           din_valid_pipe;
L93     logic [1:0]           din_tlast_pipe;
L94     logic                 bypass_pipe;
L97     logic [3:0]           pattern_cycle_pipe [1:0];
L98     logic                 adv_pipe;
L100    logic [FIXED_PATTERN_MAP_WIDTH-1:0] input_pattern_map;
L159    logic [DIN_WIDTH-1:0] pattern_dout [64];
L160    logic [5:0]           sort_pattern_sel;
L174            logic [DIN_WIDTH-1:0] row_dout [MAX_ROWS];
L214        logic [CTRL_WIDTH_VP-1:0] vp_ctrl;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv)）

```systemverilog
L106    assign input_pattern_map = fixed_pattern_map(DIN_WIDTH, pattern_select);

L108    always_comb begin
L109      pattern_supported = (pattern_select != 0) &&
L110                          ENABLED_PATTERNS[pattern_select] &&
L111                          (input_pattern_map[FIXED_PATTERN_ROWS_LSB+:5] != 0);
L112      pattern_ld_arr = input_pattern_map[FIXED_PATTERN_LD_ARR_LSB+:16];
L113      pattern_max_addr = input_pattern_map[FIXED_PATTERN_MAX_ADDR_LSB+:4];
L114      pattern_latency = input_pattern_map[FIXED_PATTERN_LATENCY_LSB+:4];
L115    end

L118    always_ff @(posedge i_sclk) begin
L119      if (i_srst) begin
L120        din_valid_pipe    <= '0;
L121        din_tlast_pipe    <= '0;
L122        bypass_pipe       <= '0;
L123        pattern_cycle_pipe[0] <= '0;
L124        pattern_cycle_pipe[1] <= '0;
L125        for (p = 0; p < NUM_CYCLES; p = p + 1) begin
L126          din_pipe[p] <= '0;
L127        end
L128      end
L129      else begin
L130        din_valid_pipe[0] <= din_valid && !din_wait;
L131        din_valid_pipe[1] <= din_valid_pipe[0];
L132        din_tlast_pipe[0] <= din_tlast;
L133        din_tlast_pipe[1] <= din_tlast_pipe[0];
L134        bypass_pipe       <= din_bypass;
L135        pattern_cycle_pipe[0] <= pattern_cycle;
L136        pattern_cycle_pipe[1] <= pattern_cycle_pipe[0];
L137  
L138        for (p = 1; p < NUM_CYCLES; p = p + 1) begin
L139          din_pipe[p] <= adv_pipe ? din_pipe[p-1] : din_pipe[p];
L140        end
L141        din_pipe[0] <= adv_pipe ? din : din_pipe[0];
L142      end
L143    end

L145    assign adv_pipe = din_valid && (!din_stall || din_wait);

L150        assign sorter_din[cycle_idx*DIN_WIDTH+:DIN_WIDTH] = din_pipe[cycle_idx];

L171            assign pattern_dout[pat_id] = sorter_din[0+:DIN_WIDTH];

L184                  assign row_dout[row][obit] = sorter_din[SELECT];

L187                  assign row_dout[row][obit] = 1'b0;

L192            assign pattern_dout[pat_id] = row_dout[pattern_cycle_pipe[1]];

L196          assign pattern_dout[pat_id] = '0;

L203    assign sort_pattern_sel = !bypass_pipe && ENABLED_PATTERNS[pattern_select] ?
L204                              pattern_select : 6'd0;

L205    assign sort_dout_nxt    = pattern_dout[sort_pattern_sel];

L207    always_ff @(posedge i_sclk) begin
L208      sort_dout <= sort_dout_nxt;
L209    end

L218        always_comb begin
L219          vp_ctrl    = '0;
L220          vp_ctrl[0] = (vp_idx == 0) || duplicate;
L221        end
```

行號連結：[L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L106-L106)、[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L108-L115)、[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L118-L143)、[L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L145-L145)、[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L150-L150)、[L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L171-L171)、[L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L184-L184)、[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L187-L187)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L192-L192)、[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L196-L196)、[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L203-L204)、[L205](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L205-L205)、[L207](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L207-L209)、[L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L218-L221)

</details>
