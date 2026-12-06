# `packetizer`：排程與設定 RAM

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › [`packetizer`](packetizer.md) › **排程與設定 RAM**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`packetizer`](packetizer.md)。

## 概要

排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 `PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 [packetizer_raw10](../timing/packetizer_raw10.svg)。

## 重點

- **排程是可程式的**：像素格式的轉換（例如 RAW10 解包）不寫死在 RTL，而是寫進三組 16 列的 RAM，由 FSM 一列一列執行。
- **每一列 = 讀不讀輸入 + 怎麼排列 + 寫到哪個 VP**：`ld_arr` 決定讀入、SORT / CLEAR RAM 決定位元組怎麼重排、VP RAM 決定輸出到哪個虛擬埠。
- **輸入速率會被排程降低**：`ld_arr` 某列為 0 時那一拍不讀輸入，上游會被 stall。
- **設定順序有講究**：先寫 `pack_ctrl` 再寫 RAM；串流進行中改 RAM 會打亂排程。

## 圖

[![排程與設定 RAM](packetizer-prog.svg)](packetizer-prog.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 控制暫存器 `pack_ctrl`（0x0100_000C）

[packetizer_top.sv#L128–L138](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L128-L138)：

| 位元 | 欄位 | 意義 |
|---|---|---|
| [15:0] | `ld_arr` | 每一列是否讀入新的輸入拍（bit k = 第 k 列） |
| [16] | `pad_enable` | frame 結尾補齊 |
| [17] | `duplicate` | 每一拍同時寫到所有 VP |
| [23:20] | `max_addr` | 排程的最後一列（0–15），到了繞回 0 |
| [27:24] | `latency` | 開始輸出前先累積幾拍歷史（實際只能到 8，見 PK 系列注意事項） |
| [28] | 致能 | 0 = bypass（資料原樣通過） |

### 設定 RAM 的寫法

`pack_ram_addr`（0x04）[15:4] 選 RAM、[3:0] 選列；寫 `pack_ram_data`（0x08）一次寫入一個 RAM 的一列 32 bit。三組 RAM 依序排成 CLEAR、SORT、VP，每個 32 bit × 16 列。
順序：先寫 `pack_ctrl`，再逐列寫 RAM——每次寫 RAM 都會重新載入 `ld_arr` 的移位暫存器，所以串流進行中改 RAM 會打亂排程。

### 每一列發生什麼

1. 排程 FSM 在列 `r`：若 `ld_arr[r]` = 1，讀進一拍新的輸入，歷史管線往前推一格；否則這一列不讀（輸入端 stall）。
2. SORT RAM 第 `r` 列：每個歷史拍內的位元怎麼重新排列（例如 RAW10 解包）。
3. CLEAR RAM 第 `r` 列（延遲 `PACK_PIPE_COUNT` 拍對齊）：每個輸出單位要從哪一個歷史拍取。
4. VP RAM 第 `r` 列：這一拍的結果屬於哪個 VP（`select`），是否 commit 寫入。
5. 列號加一，到 `max_addr` 繞回 0。一個 line 結束時，若 `latency` ≠ 0 進 WAIT2，不讀輸入、把歷史排空。

## 相關

- 本頁也說明上層 [`packetizer_top`](README.md) 的「排程 FSM」。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

#### 輸入歷史 din_pipe

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `din`、`din_stall`、`din_valid`、`din_wait` |
| ← | `din_*（輸入埠）` | `din_tlast`、`din_tuser` |
| → | `vp_inst` | `din_tlast_pipe`、`din_valid_pipe` |
| → | `sort_inst` | `sort_din`、`tuser_pipe` |

#### 設定 RAM

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `ram_addr`、`ram_wr`、`ram_wr_data` |
| → | `sort_inst` | `sort_sel` |

### 原始碼

#### 輸入歷史 din_pipe

**宣告**

```systemverilog
L99   logic [PACK_PIPE_COUNT:0]                       din_valid_pipe;
L100  logic [PACK_PIPE_COUNT:0]                       din_tlast_pipe;
L141  logic [DIN_WIDTH-1:0] sort_din [NUM_CYCLES-1:0];
L142  logic [W_USER-1:0]    tuser_pipe [PACK_PIPE_COUNT+1];
```

**用到上面訊號的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv)）

```systemverilog
L146  always @(posedge i_sclk) begin
L147    if (i_srst) begin
L148      for (p=0;p<=PACK_PIPE_COUNT;p=p+1) begin
L149        ram_addr_pipe[p]   <= '0;
L150        din_valid_pipe [p] <= '0;
L151        din_tlast_pipe[p]  <= '0;
L152        tuser_pipe[p]      <= '0;
L153        ram_wr_pipe[p]     <= '0;
L154      end
L155      for (q=0;q<NUM_CYCLES;q=q+1) begin
L156        din_pipe[q] <= '0;
L157      end
L158    end
L159    else begin
L160      ram_addr_pipe[0]   <= ram_addr;
L161      din_valid_pipe [0] <= din_valid && !din_wait;
L162      tuser_pipe[0]      <= din_tuser;
L163      din_tlast_pipe[0]  <= din_tlast;
L164      ram_wr_pipe[0]     <= ram_wr;
L165      for (p=1;p<=PACK_PIPE_COUNT;p=p+1) begin
L166        ram_addr_pipe[p]   <= ram_addr_pipe[p-1];
L167        din_valid_pipe [p] <= din_valid_pipe [p-1];
L168        tuser_pipe[p]      <= tuser_pipe[p-1];
L169        din_tlast_pipe[p]  <= din_tlast_pipe[p-1];
L170        ram_wr_pipe[p]     <= ram_wr_pipe[p-1];
L171      end
L172      for (q=1;q<NUM_CYCLES;q=q+1) begin
L173        din_pipe[q] <= adv_pipe ? din_pipe[q-1] : din_pipe[q];
L174      end
L175      din_pipe[0] <= adv_pipe ? din : din_pipe[0];
L176    end
L177  end

L178  assign sort_din = din_pipe;

L179  assign adv_pipe = (din_valid&&(!din_stall||din_wait));  // Only stall the pipe when not in wait state (latency)

L214        assign sort_dout[k0*SORT_RESOLUTION+:SORT_RESOLUTION] = tuser_pipe[PACK_PIPE_COUNT][0]                         ? sort_dout_tmp[0][k0*SORT_RESOLUTION+:SORT_RESOLUTION]: // Bypass
L215                                                                (cycle_sel[k0*CYCLE_SEL_WIDTH+:CYCLE_SEL_WIDTH] == '0) ? '0                                                   : // Clear the bit region,
L216                                                                sort_dout_tmp[cycle_sel[k0*CYCLE_SEL_WIDTH+:CYCLE_SEL_WIDTH] - 1][k0*SORT_RESOLUTION+:SORT_RESOLUTION]        ; // or select which cycle

L220      always_ff @ (posedge i_sclk) begin
L221        sort_dout <= sort_din[0];
L222      end

L240      assign vp_ctrl[0] = (tuser_pipe[PACK_PIPE_COUNT][3:2] == i) || ((i == 0) && bp_wr_en); // Virtual Port select via tuser

L277  assign bp_wr_en = (tuser_pipe[PACK_PIPE_COUNT][0]);
```

行號連結：[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L146-L177)、[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L178-L178)、[L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L179-L179)、[L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L214-L216)、[L220](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L220-L222)、[L240](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L240-L240)、[L277](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L277-L277)

#### 設定 RAM

**宣告**

```systemverilog
L188  logic [(CTRL_WIDTH_SORT*NUM_CYCLES)-1:0] sort_sel;
```

**用到上面訊號的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv)）

```systemverilog
L110    always @ (posedge i_sclk) begin
L111      if (i_srst) begin
L112        cfg_mem                                <= '{default:'0};
L113        w_ram_dout[k*RAM_D_WIDTH+:RAM_D_WIDTH] <= '0;
L114      end
L115      else begin
L116        if (ram_we[k]) begin
L117          cfg_mem[ram_addr_mux[m][0+:RAM_ADDR_WIDTH]] <= ram_wr_data;
L118        end
L119        w_ram_dout[k*RAM_D_WIDTH+:RAM_D_WIDTH] <= cfg_mem[ram_addr_mux[m][0+:RAM_ADDR_WIDTH]];
L120      end
L121    end

L129  assign ram_addr_mux[1] = ram_addr;    // Sort

L133  assign ram_wr_mux[1] = ram_wr;

L146  always @(posedge i_sclk) begin
L147    if (i_srst) begin
L148      for (p=0;p<=PACK_PIPE_COUNT;p=p+1) begin
L149        ram_addr_pipe[p]   <= '0;
L150        din_valid_pipe [p] <= '0;
L151        din_tlast_pipe[p]  <= '0;
L152        tuser_pipe[p]      <= '0;
L153        ram_wr_pipe[p]     <= '0;
L154      end
L155      for (q=0;q<NUM_CYCLES;q=q+1) begin
L156        din_pipe[q] <= '0;
L157      end
L158    end
L159    else begin
L160      ram_addr_pipe[0]   <= ram_addr;
L161      din_valid_pipe [0] <= din_valid && !din_wait;
L162      tuser_pipe[0]      <= din_tuser;
L163      din_tlast_pipe[0]  <= din_tlast;
L164      ram_wr_pipe[0]     <= ram_wr;
L165      for (p=1;p<=PACK_PIPE_COUNT;p=p+1) begin
L166        ram_addr_pipe[p]   <= ram_addr_pipe[p-1];
L167        din_valid_pipe [p] <= din_valid_pipe [p-1];
L168        tuser_pipe[p]      <= tuser_pipe[p-1];
L169        din_tlast_pipe[p]  <= din_tlast_pipe[p-1];
L170        ram_wr_pipe[p]     <= ram_wr_pipe[p-1];
L171      end
L172      for (q=1;q<NUM_CYCLES;q=q+1) begin
L173        din_pipe[q] <= adv_pipe ? din_pipe[q-1] : din_pipe[q];
L174      end
L175      din_pipe[0] <= adv_pipe ? din : din_pipe[0];
L176    end
L177  end

L211      assign sort_sel = ram_dout[RAM_OFFSET_VEC[1]*RAM_D_WIDTH+:RAM_WIDTH_VEC[1]];
```

行號連結：[L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L110-L121)、[L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L129-L129)、[L133](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L133-L133)、[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L146-L177)、[L211](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L211-L211)

</details>
