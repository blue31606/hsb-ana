# `pause_gen`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`pause_gen`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`pause_gen`](README.md)。

## 概要

產生 Ethernet PAUSE 訊框的控制。`i_start` 上升時（且目前不忙）IDLE → LOAD → CNT_QUANTA：`en_pause` 拉起，由 `pause_to_axis` 送出 PAUSE 封包，並倒數 pause quanta，數完到 DONE。`i_start` 下降沿時進 RESUME_TRAFFIC：再送一次（quanta = 0 的）PAUSE 讓對方立即恢復傳送。另外統計每秒送了幾次 PAUSE：`heartbeat`（每秒一次的脈衝）經三級同步，上升沿時把 `pause_cnt` 存到 `pause_per_sec_cnt` 並歸零；每次離開 IDLE 就加一。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `heartbeat` |
| → | `pause_to_axis` | `en_pause` |
| → | `o_axis_*（輸出埠）` | `o_axis_tuser` |

### 原始碼

**宣告**

```systemverilog
L44   logic [PAUSE_WIDTH-1:0] pause_pkt;
L45   logic [PAUSE_WIDTH-1:0] pause_pkt_be;
L47   logic [47:0] dest_mac;
L48   logic [47:0] src_mac;
L49   logic [15:0] mac_ctrl;
L50   logic [15:0] mac_opcode;
L51   logic [15:0] mac_param;
L77   logic en_pause;
L78   logic start_d1;
L80   logic [QUANTA_CLK_W-1:0] clk_cnt_quanta;
L81   logic                    clk_cnt_zero;
L82   logic [15:0] cnt_quanta;
L83   logic        is_quanta_zero;
L196  logic [15:0] pause_cnt            /* synthesis noprune */;
L197  logic [15:0] pause_per_sec_cnt    /* synthesis noprune */;
L198  logic [2:0]  heartbeat_sync       /* synthesis noprune */;
L199  logic        idle_reg             /* synthesis noprune */;
L222  logic [15:0]    lowest_pause_quanta /* synthesis noprune */;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv)）

```systemverilog
L53   assign dest_mac = 48'h0180_C200_0001;

L54   assign src_mac  = i_dev_mac_addr;

L55   assign mac_ctrl = 16'h8808;

L56   assign mac_opcode = 16'h0001;

L57   assign mac_param = i_start ? i_pause_time : '0;

L59   assign pause_pkt = {dest_mac,src_mac,mac_ctrl,mac_opcode,mac_param};

L64     assign pause_pkt_be[j*8+:8] = pause_pkt[(PAUSE_WIDTH/8-1-j)*8+:8];

L85   always_ff @(posedge pclk) begin
L86     if (rst) begin
L87       state           <= IDLE;
L88       en_pause        <= 1'b0;
L89     end
L90     else begin
L91       if ({start_d1, i_start} == 2'b10) begin
L92         state    <= RESUME_TRAFFIC;
L93         en_pause <= 1'b0;
L94       end
L95       else begin
L96         case(state)
L97           IDLE: begin
L98             state       <= i_start && ~o_busy ? LOAD : IDLE;
L99             en_pause    <= i_start && ~o_busy ? 1'b1 : 1'b0;
L100          end
L101          LOAD: begin
L102            state       <= |cnt_quanta ? CNT_QUANTA : LOAD;
L103            en_pause    <= 1'b1;
L104          end
L105          CNT_QUANTA: begin
L106            state       <= is_quanta_zero ? DONE : CNT_QUANTA;
L107            en_pause    <= 1'b1;
L108          end
L109          RESUME_TRAFFIC: begin
L110            state       <= DONE;
L111            en_pause    <= 1'b1;
L112          end
L113          DONE: begin
L114            state      <= IDLE;
L115            en_pause   <= 1'b0;
L116          end
L117          default: begin
L118            state      <= IDLE;
L119            en_pause   <= 1'b0;
L120          end
L121        endcase
L122      end
L123    end
L124  end

L126  always_ff @(posedge pclk) begin
L127    if (rst) begin
L128      start_d1 <= 1'b0;
L129    end
L130    else begin
L131      start_d1 <= i_start;
L132    end
L133  end

L135  always_ff @(posedge pclk) begin
L136    if (rst) begin
L137      cnt_quanta     <= '0;
L138      clk_cnt_quanta <= '0;
L139      clk_cnt_zero   <= 1'b1;
L140    end
L141    else begin
L142      if ({start_d1, i_start} == 2'b10) begin
L143        cnt_quanta <= '0;
L144      end
L145      else begin
L146        if (state == LOAD) begin
L147          cnt_quanta     <= i_pause_time;
L148          clk_cnt_quanta <= QUANTA_CLK_W'(NUM_CLK_PER_QUANTA);
L149          clk_cnt_zero   <= (NUM_CLK_PER_QUANTA == 0);
L150        end
L151        else if (state == CNT_QUANTA) begin
L152          if (clk_cnt_zero) begin
L153            clk_cnt_quanta <= QUANTA_CLK_W'(NUM_CLK_PER_QUANTA);
L154            clk_cnt_zero   <= (NUM_CLK_PER_QUANTA == 0);
L155            if (|cnt_quanta) begin
L156              cnt_quanta <= cnt_quanta - 16'h1;
L157            end
L158            else begin
L159              cnt_quanta <= '0;
L160            end
L161          end
L162          else begin
L163            clk_cnt_quanta <= clk_cnt_quanta - 1'b1;
L164            clk_cnt_zero   <= (clk_cnt_quanta == QUANTA_CLK_W'(1));
L165          end
L166        end
L167      end
L168    end
L169  end

L171  assign is_quanta_zero = ~(|cnt_quanta);

L193  assign o_axis_tuser = '0;

L201  always_ff @(posedge pclk) begin
L202    if (rst) begin
L203      heartbeat_sync                <= '0;
L204      pause_cnt                     <= '0;
L205      pause_per_sec_cnt             <= '0;
L206      idle_reg                      <= 0;
L207    end
L208    else begin
L209      heartbeat_sync                <= {heartbeat_sync[1:0], heartbeat};
L210      idle_reg                      <= (state == IDLE);
L211      if (heartbeat_sync[1] && !heartbeat_sync[2]) begin
L212        pause_cnt                   <= '0;
L213        pause_per_sec_cnt           <= pause_cnt;
L214      end
L215      else if (state != IDLE && idle_reg) begin           //Count pauses at falling edge of IDLE state.
L216        pause_cnt                   <= pause_cnt + 1'b1;
L217      end
L218    end
L219  end

L224  always_ff @(posedge pclk) begin
L225    if (rst) begin
L226      lowest_pause_quanta           <= '1;
L227    end
L228    else begin
L229      if (state == CNT_QUANTA) begin
L230        lowest_pause_quanta         <= (cnt_quanta < lowest_pause_quanta) ? cnt_quanta : lowest_pause_quanta;
L231      end
L232    end
L233  end
```

行號連結：[L53](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L53-L53)、[L54](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L54-L54)、[L55](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L55-L55)、[L56](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L56-L56)、[L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L57-L57)、[L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L59-L59)、[L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L64-L64)、[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L85-L124)、[L126](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L126-L133)、[L135](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L135-L169)、[L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L171-L171)、[L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L193-L193)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L201-L219)、[L224](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L224-L233)

</details>
