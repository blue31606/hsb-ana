# `ptp_sync`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`ptp_sync`](ptp_sync.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](ptp_sync-logic.svg)](ptp_sync-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_cf_ns`、`i_flag`、`i_follow_up_msg_vld`、`i_nano_sec`、`i_sec`、`i_seq_id`、`i_src_clkid`、`i_src_portid`、`i_sync_msg_vld`、`i_timestamp` |
| → | `其他（輸出埠）` | `o_dly_req`、`o_follow_up_cf_ns`、`o_sync_cf_ns`、`o_sync_ld`、`o_sync_t1_ts`、`o_sync_t2_ts` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv)）：

```systemverilog
L56   assign two_step = i_flag[9];

L58   always_ff @(posedge i_pclk) begin
L59     if (i_prst) begin
L60       dly_req          <= 1'b0;
L61       sync_seq_id      <= '0;
L62       sync_clkid       <= '0;
L63       sync_srcportid   <= '0;
L64       sync_t1_ts       <= '0;
L65       sync_t2_ts       <= '0;
L66       sync_cf_ns       <= '0;
L67       follow_up_cf_ns  <= '0;
L68       sync_ld          <= 1'b0;
L69       state            <= IDLE;
L70     end
L71     else begin
L72       case(state)
L73       IDLE: begin
L74         dly_req <= 1'b0;
L75         sync_ld <= 1'b0;
L76         if (i_sync_msg_vld) begin
L77           sync_seq_id    <= i_seq_id;
L78           sync_srcportid <= i_src_portid;
L79           sync_clkid     <= i_src_clkid;
L80           sync_t2_ts     <= {i_sec, i_nano_sec};
L81           sync_cf_ns     <= i_cf_ns;
L82           state          <= SYNC;
L83           if (!two_step) begin
L84             sync_ld       <= 1'b1;
L85             dly_req       <= 1'b1;
L86             follow_up_cf_ns <= '0;
L87             sync_t1_ts    <= i_timestamp;
L88             state         <= IDLE;
L89           end
L90         end
L91       end
L92       SYNC: begin
L93         dly_req <= 1'b0;
L94         sync_ld <= 1'b0;
L95         if (i_sync_msg_vld) begin
L96           sync_seq_id    <= i_seq_id;
L97           sync_srcportid <= i_src_portid;
L98           sync_clkid     <= i_src_clkid;
L99           sync_t2_ts     <= {i_sec, i_nano_sec};
L100          sync_cf_ns    <= i_cf_ns;
L101          state          <= SYNC;
L102          if (!two_step) begin
L103            sync_ld       <= 1'b1;
L104            dly_req       <= 1'b1;
L105            sync_t1_ts    <= i_timestamp;
L106            follow_up_cf_ns <= '0;
L107            state         <= IDLE;
L108          end
L109        end
L110          else if (i_follow_up_msg_vld) begin
L111          if (i_seq_id == sync_seq_id && i_src_portid == sync_srcportid && i_src_clkid == sync_clkid) begin
L112            dly_req          <= 1'b1;
L113            sync_ld          <= 1'b1;
L114            follow_up_cf_ns  <= i_cf_ns;
L115            sync_t1_ts       <= i_timestamp;
L116            state            <= IDLE;
L117          end
L118        end
L119      end
L120      endcase
L121    end
L122  end

L124  assign o_sync_t1_ts      = sync_t1_ts;

L125  assign o_sync_t2_ts      = sync_t2_ts;

L126  assign o_sync_cf_ns      = sync_cf_ns;

L127  assign o_follow_up_cf_ns = follow_up_cf_ns;

L128  assign o_sync_ld         = sync_ld;

L129  assign o_dly_req         = dly_req;
```

行號連結：[L56](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L56-L56)、[L58](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L58-L122)、[L124](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L124-L124)、[L125](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L125-L125)、[L126](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L126-L126)、[L127](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L127-L127)、[L128](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L128-L128)、[L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_sync.sv#L129-L129)
