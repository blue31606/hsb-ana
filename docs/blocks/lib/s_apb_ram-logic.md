# `s_apb_ram`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](../dp_pkt_top/README.md) › [`s_apb_ram`](s_apb_ram.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](s_apb_ram-logic.svg)](s_apb_ram-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_addr`、`i_rd_en`、`i_wr_data`、`i_wr_en` |
| → | `其他（輸出埠）` | `o_rd_data` |
| → | `u_rd_en_sync` | `reg_rden` |
| → | `u_rdy_sync` | `reg_rdy_prev` |
| → | `u_wr_en_sync` | `reg_wren` |

## 宣告

```systemverilog
L47   logic              reg_wren;
L49   logic              reg_rden;
L55   logic              reg_rdy_prev;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv)）：

```systemverilog
L61   always_ff @(posedge i_aclk) begin
L62     if (i_arst) begin
L63       reg_ready <= 0;
L64       reg_addr  <= 0;
L65       reg_wren  <= 0;
L66       reg_wdata <= 0;
L67       reg_rden  <= 0;
L68     end
L69     else begin
L70       reg_ready     <= reg_wren | reg_rden;
L71       reg_wren      <= i_apb_m2s.psel & i_apb_m2s.penable &  i_apb_m2s.pwrite;
L72       reg_rden      <= i_apb_m2s.psel & i_apb_m2s.penable & !i_apb_m2s.pwrite;
L73       if (i_apb_m2s.psel) begin
L74         reg_addr  <= i_apb_m2s.paddr[W_OFST-1:2];
L75         reg_wdata <= i_apb_m2s.pwdata;
L76       end
L77     end
L78   end

L85   assign reg_addrerr = (reg_wren || reg_rden) && !(reg_addr inside{[0:R_CTRL-1]});

L130  always @ (posedge i_pclk) begin
L131    if (i_prst) begin
L132      reg_rdy_prev  <= '0;
L133      reg_rdata_q   <= '0;
L134    end
L135    else begin
L136      reg_rdy_prev  <= (reg_wren_sync || reg_rden_sync);
L137      reg_rdata_q   <= reg_rden_sync ? ((reg_addrerr) ? 32'hBADADD12 : reg_rdata) : '0;
L138    end
L139  end

L169  always @ (posedge i_pclk) begin
L170    if (i_prst) begin
L171      addr_prev <= '0;
L172    end else begin
L173      addr_prev <= (o_rd_data_valid) ? i_addr : addr_prev;
L174    end
L175  end

L177  assign reg_wrdata      = (reg_rden_sync || reg_wren_sync) ? reg_wdata            : i_wr_data;

L178  assign reg_raddr       = (reg_rden_sync || reg_wren_sync) ? reg_addr[0+:W_COFST] : (reg_rdy_prev) ? addr_prev : i_addr;

L179  assign reg_wr_en       = (reg_rden_sync || reg_wren_sync) ? reg_wren_sync        : i_wr_en && !reg_rdy_prev;

L180  assign reg_rd_en       = (reg_rden_sync || reg_wren_sync) ? reg_rden_sync        : i_rd_en;

L181  assign o_rd_data       = reg_rdata;

L182  assign o_rd_data_valid = !(reg_rdy_prev || reg_rden_sync || reg_wren_sync);
```

行號連結：[L61](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L61-L78)、[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L85-L85)、[L130](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L130-L139)、[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L169-L175)、[L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L177-L177)、[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L178-L178)、[L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L179-L179)、[L180](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L180-L180)、[L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L181-L181)、[L182](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L182-L182)
