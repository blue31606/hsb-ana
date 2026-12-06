# `s_apb_ram`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](../dp_pkt_top/README.md) › [`s_apb_ram`](s_apb_ram.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`s_apb_ram`](s_apb_ram.md)。

## 概要

APB 可存取的 RAM，同時給使用端讀寫。APB 端（`i_aclk`）把 `psel & penable` 轉成一拍的 `reg_wren` / `reg_rden`，並鎖存位址與寫入值；這兩個脈衝經 `u_wr_en_sync` / `u_rd_en_sync` 同步到使用端時脈（`i_pclk`）。使用端時脈下 RAM 只有一個埠，所以 APB 存取優先：同步後的 APB 讀寫那一拍，RAM 位址、資料、致能都改用 APB 的值；這時 `o_rd_data_valid` 為 0，使用端的讀取被擋下，之後再用 `addr_prev` 重讀一次。APB 讀值暫存在 `reg_rdata_q`，經 `u_rdy_sync` 回到 APB 時脈當 `pready`；位址超過 `R_CTRL` 時讀值是 `0xBADADD12`。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_addr`、`i_rd_en`、`i_wr_data`、`i_wr_en` |
| → | `其他（輸出埠）` | `o_rd_data` |
| → | `u_rd_en_sync` | `reg_rden` |
| → | `u_rdy_sync` | `reg_rdy_prev` |
| → | `u_wr_en_sync` | `reg_wren` |

### 原始碼

**宣告**

```systemverilog
L45   logic [W_OFST-1:0] reg_addr;
L46   logic [W_OFST-1:0] reg_raddr;
L47   logic              reg_wren;
L48   logic [W_DATA-1:0] reg_wdata;
L49   logic              reg_rden;
L50   logic [W_DATA-1:0] reg_rdata;
L51   logic [W_DATA-1:0] reg_rdata_q;
L52   logic              reg_ready;
L53   logic              reg_err;
L54   logic              reg_addrerr;
L55   logic              reg_rdy_prev;
L56   logic              reg_rdy_prev_sync;
L57   logic [W_DATA-1:0] reg_wrdata;
L58   logic              reg_wr_en;
L59   logic              reg_rd_en;
L104  logic reg_wren_sync;
L105  logic reg_rden_sync;
L157  logic [W_COFST-1:0] addr_prev;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv)）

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

L87   always_ff @(posedge i_aclk) begin
L88     if (i_arst) begin
L89       reg_err <= 0;
L90     end
L91     else begin
L92       reg_err <= reg_addrerr;
L93     end
L94   end

L96   assign o_apb_s2m.prdata  = reg_rdata_q;

L97   assign o_apb_s2m.pready  = reg_rdy_prev_sync & i_apb_m2s.penable;

L98   assign o_apb_s2m.pserr   = reg_err           & i_apb_m2s.penable;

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

L159  always @ (posedge i_pclk) begin
L160    if ((reg_wr_en)) begin
L161      blk_mem[reg_raddr[W_COFST-1:0]] <= reg_wrdata;
L162    end
L163  
L164    if (reg_rd_en) begin
L165      reg_rdata <= blk_mem[reg_raddr[W_COFST-1:0]];
L166    end
L167  end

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

行號連結：[L61](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L61-L78)、[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L85-L85)、[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L87-L94)、[L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L96-L96)、[L97](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L97-L97)、[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L98-L98)、[L130](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L130-L139)、[L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L159-L167)、[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L169-L175)、[L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L177-L177)、[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L178-L178)、[L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L179-L179)、[L180](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L180-L180)、[L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L181-L181)、[L182](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L182-L182)

</details>
