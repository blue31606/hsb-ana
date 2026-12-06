# `virtual_port`：選段與閘控

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › [`virtual_port`](virtual_port.md) › **選段與閘控**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`virtual_port`](virtual_port.md)。

## 概要

從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO；輸出 `tvalid` 要等 FIFO 夠一包、下游正在取，或已有 frame 結尾時才放行，所以 `dp_pkt_top` 取一包時不會斷流。

## 重點

- **一個 packetizer 輸出拆成多個 VP**：每拍依 `select` 取寬向量的一段寫進該 VP 的跨時脈 FIFO。
- **讀出端要保證整包連續**：`dp_pkt` 在封包期間不看 `tvalid`，所以 VP 只在 FIFO 夠一包（或已有 frame 結尾）時才放行。
- **寫入端沒有背壓**：上游必須看 almost full 自己停，否則會溢位。

## 圖

[![選段與閘控](virtual_port-flow.svg)](virtual_port-flow.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 寫入端（packetizer 時脈）

`HOLOLINK_top` 使用 `DYNAMIC_VP = 0`：packetizer 每拍輸出一個寬向量和 `ctrl = {select, commit}`；`commit && din_valid` 時取 `din[select × VP_SIZE +: VP_SIZE]` 這一段寫進跨時脈 FIFO。FIFO 不對寫入端背壓（`NO_BACKPRESSURE`），上游要看 `almost_full`（約 7/8）停止讀取。

### 讀出端（host 時脈）的閘控

`tvalid` 只有在下列任一條件成立時才放行：

| 條件 | 意義 |
|---|---|
| FIFO 不是 almost empty | 至少有約一包的資料，取一包不會中途斷流 |
| 下游已經在取（ready） | 封包進行中，繼續送 |
| FIFO 裡已有 frame 結尾（`tlast_buffered`） | frame 最後一包可能不滿一包，不必等 |

這是因為 `dp_pkt` 在一個封包期間**不看 `tvalid`**，每拍都把資料當成有效；VP 必須保證一旦開始就能連續供應整包。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

#### 寫入選擇

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `ctrl`、`din`、`din_valid` |
| ← | `din_*（輸入埠）` | `din_tlast` |
| → | `axis_buffer` | `din_tlast_r`、`vp_wr_data`、`wr_en` |
| → | `u_in_is_last_sync` | `in_is_last` |

#### 輸出閘控

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `axis_buffer` | `fifo_aempty`、`fifo_full` |
| ← | `u_in_is_last_sync` | `in_is_last_sync` |
| → | `o_axis_*（輸出埠）` | `o_axis_tkeep`、`o_axis_tuser` |

### 原始碼

#### 寫入選擇

**宣告**

```systemverilog
L55   logic [VP_SIZE-1   :0] vp_wr_data;
L56   logic                  wr_en;
L57   logic                  din_tlast_r;
L179  logic       in_is_last;
```

**用到上面訊號的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv)）

```systemverilog
L67       assign {len,start} = ctrl;

L86         assign dsp_result = din*mult_const;                   // DSP

L93         assign select_data = din[select*VP_SIZE+:VP_SIZE*2];

L110      always_ff @(posedge i_sclk) begin
L111        if (i_srst) begin
L112          vp_buffer_r     <= '0;
L113          vp_wr_data      <= '0;
L114          wr_en           <= '0;
L115          din_valid_prev  <= '0;
L116          din_tlast_r     <= '0;
L117          cnt_r           <= '0;
L118        end
L119        else begin
L120          vp_buffer_r     <= vp_buffer;
L121          vp_wr_data      <= vp_output[VP_SIZE+:VP_SIZE];
L122          wr_en           <= (cnt >= VP_SIZE) & din_valid;
L123          din_valid_prev  <= din_valid;
L124          din_tlast_r     <= din_tlast;
L125          cnt_r           <= (din_valid) ? {1'b0,cnt[$clog2(VP_SIZE)-1:0]} : cnt_r;
L126        end
L127      end

L157    always_ff @(posedge i_sclk) begin
L158      if (i_srst) begin
L159        vp_wr_data      <= '0;
L160        wr_en           <= '0;
L161        din_tlast_r     <= '0;
L162      end
L163      else begin
L164        vp_wr_data      <= din[select*VP_SIZE+:VP_SIZE];
L165        wr_en           <= commit && din_valid;
L166        din_tlast_r     <= din_tlast;
L167      end
L168    end

L170    assign {select,commit} = ctrl;

L196  assign in_is_last = (din_tlast_r && wr_en);
```

行號連結：[L67](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L67-L67)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L86-L86)、[L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L93-L93)、[L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L110-L127)、[L157](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L157-L168)、[L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L170-L170)、[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L196-L196)

#### 輸出閘控

**宣告**

```systemverilog
L180  logic       in_is_last_sync;
L207  logic fifo_aempty;
L208  logic fifo_full;
```

**用到上面訊號的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv)）

```systemverilog
L185  always_ff @(posedge i_pclk) begin
L186    if (i_prst) begin
L187      out_is_last    <= '0;
L188      tlast_buffered <= '0;
L189    end
L190    else begin
L191      out_is_last    <= (w_axis_tvalid && o_axis_tlast && i_axis_tready);
L192      tlast_buffered <= tlast_buffered + in_is_last_sync - out_is_last;
L193    end
L194  end

L243  always_ff @(posedge i_pclk) begin
L244    if (i_prst) begin
L245      r_fifo_aempty <= '1;
L246    end
L247    else begin
L248      if (!fifo_aempty || i_axis_tready) begin
L249        r_fifo_aempty <= fifo_aempty;
L250      end
L251    end
L252  end

L254  assign  o_axis_tkeep  = '1;

L255  assign  o_axis_tuser  = '0;
```

行號連結：[L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L185-L194)、[L243](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L243-L252)、[L254](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L254-L254)、[L255](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L255-L255)

</details>
