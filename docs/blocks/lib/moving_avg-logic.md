# `moving_avg`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`ptp_calc`](../ptp_top/ptp_calc.md) › [`moving_avg`](moving_avg.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`moving_avg`](moving_avg.md)。

## 概要

2^N 點滑動平均（N = `i_cfg_avg_fact`）。每個輸入樣本先加進累加和 `data_sum_r`，同時寫進延遲 FIFO `dly_buffer`。收滿 2^N 個樣本後（`is_cnt`）每來一個新樣本：SUM 狀態讀出 FIFO 最舊的樣本，AVG 狀態把它取負放進 `data_reg`（下一拍從和中扣掉），並輸出 `avg_data = data_sum_r >> N`；SUB 狀態結束這一輪。改變 N 時清空和與 FIFO 重新累積；N = 0 時直接輸出輸入值。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `dly_buffer` | `fifo_rddata`、`fifo_rdval` |
| ← | `其他（輸入埠）` | `i_cfg_avg_fact`、`i_data`、`i_data_vld` |
| → | `dly_buffer` | `data_reg`、`fifo_rden`、`fifo_wren` |
| → | `其他（輸出埠）` | `o_data`、`o_data_vld` |

### 原始碼

**宣告**

```systemverilog
L34   logic [W_DATA+AVG_DEPTH_BITS-1:0] data_sum;
L35   logic [W_DATA+AVG_DEPTH_BITS-1:0] data_sum_r;
L36   logic [         AVG_DEPTH_BITS:0] data_cnt;
L37   logic [               W_DATA-1:0] avg_data;
L38   logic                             avg_data_vld;
L39   logic [                      1:0] avg_fact;
L40   logic [         AVG_DEPTH_BITS:0] avg_cnt;
L41   logic [W_DATA+AVG_DEPTH_BITS-1:0] data_reg;
L42   logic                             is_cnt;
L44   logic                             fifo_wren;
L45   logic                             fifo_rden;
L46   logic                             fifo_rdval;
L47   logic                             fifo_rst;
L48   logic [               W_DATA-1:0] fifo_rddata;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv)）

```systemverilog
L52   assign is_cnt = (avg_cnt == data_cnt) ? 1'b1 : 1'b0;

L53   assign data_sum = data_sum_r + data_reg;

L55   always_ff @(posedge i_clk) begin
L56     if (i_rst) begin
L57       data_sum_r   <= 'd0;
L58       data_cnt     <= 'd0;
L59       data_reg     <= 'd0;
L60       avg_data     <= 'd0;
L61       avg_data_vld <= 1'b0;
L62       avg_fact     <= 'd0;
L63       avg_cnt      <= 'd0;
L64       fifo_wren    <= 1'b0;
L65       fifo_rst     <= 1'b0;
L66       state        <= IDLE;
L67     end
L68     else begin
L69       data_sum_r <= data_sum;
L70       data_reg   <= 'd0;
L71   
L72       case (state)
L73       IDLE: begin
L74         fifo_wren    <= 1'b0;
L75         fifo_rst     <= 1'b0;
L76         avg_data_vld <= 1'b0;
L77         avg_cnt      <= 1'b1 << i_cfg_avg_fact;
L78         avg_fact     <= i_cfg_avg_fact;
L79   
L80         if (i_cfg_avg_fact != avg_fact) begin
L81           data_sum_r <= 'd0;
L82           fifo_rst   <= 1'b1;
L83           data_cnt   <= 'd0;
L84         end
L85   
L86         if (i_data_vld && !is_cnt) begin
L87           data_cnt <= data_cnt + 1'b1;
L88         end
L89   
L90         if (i_cfg_avg_fact == 'd0) begin
L91           avg_data     <= i_data;
L92           avg_data_vld <= i_data_vld;
L93           state        <= IDLE;
L94         end
L95         else begin
L96           if (i_data_vld) begin
L97             data_reg  <= i_data;
L98             fifo_wren <= 1'b1;
L99             state     <= SUM;
L100          end
L101        end
L102      end
L103      SUM: begin
L104        fifo_wren <= 1'b0;
L105        fifo_rst  <= 1'b0;
L106        if (is_cnt) begin
L107          state <= AVG;
L108        end
L109        else begin
L110          state <= IDLE;
L111        end
L112      end
L113      AVG: begin
L114        data_reg     <= -signed'({1'b0,fifo_rddata});
L115        avg_data     <= data_sum_r >> avg_fact;
L116        avg_data_vld <= 1'b1;
L117        state        <= SUB;
L118      end
L119      SUB: begin
L120        avg_data_vld <= 1'b0;
L121        state        <= IDLE;
L122      end
L123      endcase
L124    end
L125  end

L127  assign fifo_rden = is_cnt && (state == SUM);

L152  assign o_data     = avg_data;

L153  assign o_data_vld = avg_data_vld;
```

行號連結：[L52](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L52-L52)、[L53](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L53-L53)、[L55](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L55-L125)、[L127](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L127-L127)、[L152](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L152-L152)、[L153](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L153-L153)

</details>
