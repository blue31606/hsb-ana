# `dp_pkt`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › [`dp_pkt`](dp_pkt.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](dp_pkt-logic.svg)](dp_pkt-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `frame_crc_inst` | `crc_out` |
| ← | `i_axis_*（輸入埠）` | `i_axis_tlast` |
| ← | `其他（輸入埠）` | `i_crc`、`i_gnt_idx`、`i_pkt_len`、`i_pkt_len_en`、`i_tlast_done` |
| → | `frame_crc_inst` | `crc_axis_tdata`、`crc_in` |
| → | `o_axis_*（輸出埠）` | `o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| → | `其他（輸出埠）` | `o_crc`、`o_crc_idx`、`o_crc_valid`、`o_hif_not_busy_soon`、`o_unsync`、`o_unsync_cnt` |
| → | `o_*（輸出埠）` | `o_tlast` |

## 宣告

```systemverilog
L210  logic [31:0]       crc_in;
L211  logic [31:0]       crc_out;
L212  logic [W_DATA-1:0] crc_axis_tdata;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv)）：

```systemverilog
L120  always_ff @(posedge i_pclk) begin
L121    if (i_prst) begin
L122      gnt_onehot <= '0;
L123    end
L124    else begin
L125      if (!pkt_active && i_pkt_len_en) begin
L126        gnt_onehot <= (1 << i_gnt_idx);
L127      end
L128      else begin
L129        gnt_onehot <= gnt_onehot;
L130      end
L131    end
L132  end

L134  always_ff @(posedge i_pclk) begin
L135    if (i_prst) begin
L136      pkt_active        <= '0;
L137      pkt_tready        <= '0;
L138      gnt_idx           <= '0;
L139      pkt_pad           <= '0;
L140      pkt_cnt           <= 'd1;
L141      pkt_pad_cnt       <= '0;
L142      sif_tlast         <= '0;
L143      unsync_cnt        <= '0;
L144      unsync            <= '0;
L145      pkt_len           <= '0;
L146    end
L147    else begin
L148      unsync_cnt     <= pkt_pad_cnt + last_cycle_pad;
L149      if (pkt_active) begin
L150        if (i_axis_tready) begin
L151          if (i_axis_tlast [gnt_idx]) begin
L152            sif_tlast[gnt_idx] <= '1;
L153          end
L154          if (pkt_cnt == pkt_len) begin
L155            pkt_active <= '0;
L156            pkt_tready <= '0;
L157            pkt_cnt    <= 'd1;
L158          end
L159          else begin
L160            pkt_cnt <= pkt_cnt + 1;
L161            unsync  <= (i_axis_tlast [gnt_idx]) ? '1 : unsync;
L162          end
L163          pkt_pad     <= (i_axis_tlast [gnt_idx]) ? '1 : pkt_pad;
L164          pkt_tready  <= ((pkt_cnt == pkt_len) || (i_axis_tlast [gnt_idx])) ? '0 : pkt_tready;
L165          pkt_pad_cnt <= (pkt_pad) ? pkt_pad_cnt + 1 : pkt_pad_cnt;
L166        end
L167      end
L168      else begin
L169        pkt_cnt           <= 'd1;
L170        if (i_tlast_done) begin
L171          sif_tlast <= '0;
L172        end
L173        if (i_pkt_len_en) begin
L174          pkt_active  <= '1;
L175          pkt_tready  <= '1;
L176          pkt_pad_cnt <= 'd0;
L177          gnt_idx     <= i_gnt_idx;
L178          pkt_len     <= i_pkt_len;
L179          pkt_pad     <= '0;
L180          unsync      <= '0;
L181        end
L182      end
L183    end
L184  end

L194  assign o_hif_not_busy_soon = hif_not_busy_soon;

L202  assign o_tlast      = sif_tlast;

L203  assign o_unsync_cnt = unsync_cnt;

L204  assign o_unsync     = unsync;

L226  always_ff @(posedge i_pclk) begin
L227    crc_axis_tdata    <= i_axis_tdata  [gnt_idx];
L228  end

L230  always_ff @(posedge i_pclk) begin
L231    if (i_prst) begin
L232      crc_in    <= '1;
L233      crc_val   <= '0;
L234      crc_ld    <= '0;
L235      crc_valid <= '0;
L236    end
L237    else begin
L238      crc_valid <= (i_pkt_len_en) ? '1 : crc_valid;
L239      crc_ld    <= {crc_ld[0], i_pkt_len_en};  // Takes 2 cycles to latch crc_idx, then 1 cycle to load crc_in
L240      crc_in    <= crc_val                ? crc_out: // Advance
L241                   (crc_ld[1:0] == 2'b10) ? i_crc  : // Load
L242                                             crc_in ; // Hold
L243      crc_val        <=  (arb_axis_tvalid && i_axis_tready && pkt_active && !pkt_pad);
L244    end
L245  end

L247  assign o_crc       = crc_in;

L248  assign o_crc_idx   = gnt_idx;

L249  assign o_crc_valid = crc_valid;

L254  assign o_axis_tvalid   = arb_axis_tvalid;

L256  assign o_axis_tlast    = arb_axis_tlast;

L257  assign o_axis_tkeep    = arb_axis_tkeep;
```

行號連結：[L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L120-L132)、[L134](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L134-L184)、[L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L194-L194)、[L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L202-L202)、[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L203-L203)、[L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L204-L204)、[L226](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L226-L228)、[L230](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L230-L245)、[L247](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L247-L247)、[L248](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L248-L248)、[L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L249-L249)、[L254](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L254-L254)、[L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L256-L256)、[L257](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L257-L257)
