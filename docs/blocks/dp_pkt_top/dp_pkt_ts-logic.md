# `dp_pkt_ts`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › [`dp_pkt_ts`](dp_pkt_ts.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](dp_pkt_ts-logic.svg)](dp_pkt_ts-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_reg_fifo` | `fifo_dval`、`fifo_empty` |
| ← | `u_priority_arb` | `gnt` |
| ← | `其他（輸入埠）` | `i_ram_rd` |
| → | `u_priority_arb` | `arb_req` |
| → | `u_reg_fifo` | `fifo_rd` |
| → | `u_dp_ram` | `lsb_rd`、`lsb_wr`、`ram_wr`、`ram_wr_addr` |

## 宣告

```systemverilog
L41   logic              fifo_rd;
L42   logic              fifo_dval;
L44   logic              fifo_empty;
L73   logic [W_INPT-1:0] ram_wr_addr;
L74   logic              ram_wr;
L76   logic [N_INPT-1:0] arb_req;
L77   logic [N_INPT-1:0] gnt;
L80   logic [1:0]        lsb_wr;
L81   logic [1:0]        lsb_rd;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv)）：

```systemverilog
L84   always_ff @(posedge i_pclk) begin
L85     if (i_prst) begin
L86       arb_req      <= '0;
L87       fifo_rd      <= '0;
L88       fifo_active  <= '0;
L89       fifo_empty_r <= '1;
L90       gnt_r        <= '0;
L91     end
L92     else begin
L93       gnt_r <= fifo_active ? gnt : '0;
L94       if (!fifo_empty && !fifo_rd) begin
L95         if (!fifo_active) begin
L96           arb_req     <= req;
L97           fifo_rd     <= '0;
L98           fifo_active <= '1;
L99         end
L100        else if (arb_req == '0) begin
L101          arb_req     <= '0;
L102          fifo_rd     <= '1; // Pop fifo if all requests are served
L103          fifo_active <= '0;
L104        end
L105        else begin
L106          arb_req     <= arb_req & ~gnt; // Clear each served request
L107          fifo_rd     <= '0;
L108          fifo_active <= '1;
L109        end
L110      end
L111      else begin
L112        arb_req     <= '0;
L113        fifo_rd     <= '0;
L114        fifo_active <= '0;
L115      end
L116    end
L117  end

L150      always_ff @(posedge i_pclk) begin
L151        if (i_prst) begin
L152          rd_ptr[j] <= '0;
L153          wr_ptr[j] <= '0;
L154        end
L155        else begin
L156          if (ram_wr && (j==gnt_idx)) begin
L157            wr_ptr[j] <= wr_ptr[j] + 1;
L158          end
L159          if (i_ram_rd && (j==i_ptp_sel)) begin
L160            rd_ptr[j] <= rd_ptr[j] + 1;
L161          end
L162        end
L163      end

L168  assign lsb_wr = wr_ptr[gnt_idx];

L169  assign lsb_rd = rd_ptr[i_ptp_sel];

L199  assign ram_wr_addr = gnt_idx;

L200  assign ram_wr      = |gnt_r;
```

行號連結：[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L84-L117)、[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L150-L163)、[L168](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L168-L168)、[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L169-L169)、[L199](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L199-L199)、[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L200-L200)
