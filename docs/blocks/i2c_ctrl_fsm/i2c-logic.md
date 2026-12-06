# `i2c`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`i2c_ctrl_fsm`](README.md) › [`i2c`](i2c.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`i2c`](i2c.md)。

## 概要

I2C 位元組層控制器（一次一個 byte）。時脈：`clk_div_cnt` 分頻產生 `tick`，每個 I2C 位元分成四相（`pcnt` 0–3），SCL 在第 1、3 相改變，SDA 在 tick 時更新，所以 SDA 永遠在 SCL 為低時切換。狀態機 IDLE 依命令（`start` / `read` / `write` / `stop`）進 START、RESTART（已在 busy 中又要 start）、WRITE、READ 或 STOP；WRITE / READ 以 `idx` 從第 7 位數到第 0 位，每位元四相，讀取時在每位元取樣 `sda_i` 存入 `dout_r`；之後進 ACK（讀取時可選 ACK_STRETCH 延長）——寫入時取樣從端的 ACK 成 `ack_out`，讀取時送出 `ack_in`。從端拉住 SCL（clock stretching，`scl_oen && !scl_i`）時分頻計數暫停。`timeout_cnt` 在 SDA / SCL 被拉低或 busy 時累加，達到 `i2c_scl_timeout` 就設 arbitration lost（`al`），立即回 IDLE。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `ack_in`、`ack_stretch`、`din`、`i2c_scl_timeout`、`read`、`scl_i`、`sda_i`、`start`、`stop`、`write` |
| → | `其他（輸出埠）` | `ack_out`、`cmd_ack`、`dout`、`i2c_al`、`i2c_busy`、`idle`、`scl_o`、`scl_oen`、`sda_o`、`sda_oen` |

### 原始碼

**宣告**

```systemverilog
L66   logic [7:0]  din_r;
L67   logic [7:0]  dout_r;
L68   logic [2:0]  idx;
L69   logic [1:0]  pcnt;
L70   logic [15:0] clk_div_cnt;
L71   logic        clk_inc;
L72   logic [31:0] timeout_cnt;
L73   logic        al;
L74   logic        tick;
L75   logic        tick_high;
L76   logic        tick_low;
L77   logic        sda,sda_r;
L78   logic        scl,scl_r;
L79   logic        peri_ack;
L80   logic        idle_delay;
L81   logic        is_busy;
L82   logic        peri_stretch;
L83   logic        peri_stretch_r;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv)）

```systemverilog
L85   always_ff @(posedge clk) begin
L86     if (rst) begin
L87       state      <= I2C_IDLE;
L88       sda_r      <= '1;
L89       scl_r      <= '1;
L90       ack_out    <= '1;
L91       state_prev <= I2C_IDLE;
L92       al         <= '0;
L93       peri_ack   <= '1;
L94       idle_delay <= '0;
L95       is_busy    <= '0;
L96       dout_r     <= '0;
L97       idx        <= '0;
L98     end
L99     else begin
L100      idle_delay <= (state_prev == I2C_IDLE);  // Delay in Idle state for 1 extra cycle
L101      is_busy    <= (state==I2C_WRITE) ? 1'b1    :
L102                    (stop)             ? 1'b0    :
L103                                          is_busy ;
L104      if ((state != I2C_WRITE) && (state != I2C_READ)) begin
L105        idx   <= '1;
L106      end
L107      else if (tick) begin
L108        idx   <= idx - (pcnt == '1);
L109      end
L110  
L111      if (al) begin
L112        state <= I2C_IDLE;
L113      end
L114      else if (((pcnt == '1) && tick) || (state == I2C_IDLE && idle_delay)) begin
L115        state <= state_nxt;
L116        if (state == I2C_READ) begin
L117          dout_r[idx] <= sda_i;
L118        end
L119      end
L120      sda_r      <= (tick) ? sda : sda_r;
L121      scl_r      <= (((pcnt == 2'b11) || (pcnt == 2'b01)) && tick) ? scl : scl_r;
L122      state_prev <= state;
L123      ack_out    <= (state == I2C_IDLE)                                     ? 1'b1   :
L124                    ((state == I2C_ACK) && ((pcnt == 'd2) || peri_stretch)) ? sda_i  :
L125                                                                              ack_out;
L126      al         <= ((timeout_cnt == i2c_scl_timeout) && (state != I2C_IDLE));
L127      peri_ack   <= (state == I2C_WRITE) ? 1'b1     :
L128                    (state == I2C_READ ) ? ack_in   :
L129                                           peri_ack;
L130    end
L131  end

L135  always_ff @(posedge clk) begin
L136    if (rst) begin
L137      din_r <= '0;
L138    end
L139    else begin
L140      if (state == I2C_IDLE) begin
L141        din_r <= din;
L142      end
L143    end
L144  end

L151  always_ff @(posedge clk) begin
L152    if (rst) begin
L153      pcnt           <= '0;
L154      clk_div_cnt    <= 'd1;
L155      timeout_cnt    <= '0;
L156      peri_stretch_r <= '0;
L157    end
L158    else begin
L159      if (state == I2C_IDLE) begin
L160        pcnt        <= '0;
L161        timeout_cnt <= '0;
L162      end
L163      else begin
L164        if (tick) begin
L165          clk_div_cnt <= 'd1;
L166          pcnt        <= pcnt + 1'b1;
L167        end
L168        else if (clk_inc && peri_stretch) begin // Reset the counter when the stretch starts
L169          clk_div_cnt    <= 'd1;
L170          peri_stretch_r <= '1;
L171        end
L172        else if (peri_stretch_r) begin  // Don't increment until the stretch is over
L173          clk_div_cnt    <= clk_div_cnt;
L174          peri_stretch_r <= peri_stretch;
L175        end
L176        else begin
L177          clk_div_cnt <= clk_div_cnt + 1'b1;
L178        end
L179        timeout_cnt <= (!sda_i || !scl || (is_busy)) ? timeout_cnt + 1'b1 : '0;
L180      end
L181    end
L182  end

L183  assign tick_low  = (clk_div_cnt >= ((clk_cnt>>1) + clk_cnt[0]));

L184  assign tick_high = (clk_div_cnt >= (clk_cnt>>1));

L185  assign clk_inc = ((tick_high && (pcnt[1])) || (tick_low));

L186  assign tick = clk_inc && !peri_stretch;

L187  assign peri_stretch = (scl_oen && !scl_i);

L192  always_comb begin
L193    state_nxt = state;
L194    case (state)
L195      I2C_IDLE: begin
L196        if ((read | write | stop) & (!cmd_ack)) begin
L197          state_nxt = (start && is_busy) ? I2C_RESTART:
L198                      (start)            ? I2C_START:
L199                      (read )            ? I2C_READ:
L200                      (write)            ? I2C_WRITE:
L201                      (stop )            ? I2C_STOP:
L202                                            I2C_IDLE;
L203        end
L204      end
L205      I2C_START: begin
L206        state_nxt = I2C_WRITE;
L207      end
L208      I2C_WRITE: begin
L209        state_nxt = (idx == '0) ? I2C_ACK : I2C_WRITE;
L210      end
L211      I2C_READ: begin
L212        state_nxt = (idx == '0) ? (ack_stretch) ? I2C_ACK_STRETCH : I2C_ACK : I2C_READ;
L213      end
L214      I2C_ACK_STRETCH: begin
L215        state_nxt = (ack_stretch) ? I2C_ACK_STRETCH : I2C_ACK;
L216      end
L217      I2C_ACK: begin
L218        state_nxt = (stop || (peri_ack & ack_out)) ? I2C_STOP : I2C_IDLE;
L219      end
L220      I2C_STOP: begin
L221        state_nxt = I2C_IDLE;
L222      end
L223      I2C_RESTART: begin
L224        state_nxt = I2C_WRITE;
L225      end
L226    endcase
L227  end

L233  always_comb begin
L234    sda = sda_r;
L235    scl = scl_r;
L236    case (state)
L237      I2C_IDLE: begin
L238        sda = sda_r;
L239        scl = scl_r;
L240      end
L241      I2C_START: begin
L242        if (pcnt == 'd2) begin
L243          sda = 1'b0;
L244        end
L245        scl = 1'b1;
L246      end
L247      I2C_WRITE: begin
L248        if (pcnt == 'd1) begin
L249          sda = din_r[idx];
L250        end
L251        scl = !scl;
L252      end
L253      I2C_READ: begin
L254        if (pcnt == 'd1) begin
L255          sda = 1'b1;
L256        end
L257        scl = !scl;
L258      end
L259      I2C_ACK_STRETCH: begin
L260        sda = 1'b0;
L261        scl = !scl;
L262      end
L263      I2C_ACK: begin
L264        if (pcnt == 'd1) begin
L265          sda = peri_ack;
L266        end
L267        scl = !scl;
L268      end
L269      I2C_STOP: begin
L270        if (pcnt == 'd3) begin
L271          sda = 1'b1;
L272        end
L273        else if (pcnt == 'd1) begin
L274          sda = 1'b0;
L275        end
L276        scl = !scl;
L277      end
L278      I2C_RESTART: begin
L279        if (pcnt == 'd3) begin
L280          sda = 1'b0;
L281        end
L282        scl = !scl_r;
L283      end
L284    endcase
L285  end

L287  assign cmd_ack  = ((state == I2C_IDLE) && (state_prev != I2C_IDLE));

L288  assign i2c_busy = (state != I2C_IDLE);

L289  assign i2c_al   = al;

L290  assign idle     = !i2c_busy;

L291  assign dout     = dout_r;

L294  assign scl_o   = '0;

L295  assign scl_oen = scl;

L296  assign sda_o   = '0;

L297  assign sda_oen = sda;
```

行號連結：[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L85-L131)、[L135](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L135-L144)、[L151](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L151-L182)、[L183](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L183-L183)、[L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L184-L184)、[L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L185-L185)、[L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L186-L186)、[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L187-L187)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L192-L227)、[L233](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L233-L285)、[L287](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L287-L287)、[L288](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L288-L288)、[L289](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L289-L289)、[L290](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L290-L290)、[L291](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L291-L291)、[L294](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L294-L294)、[L295](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L295-L295)、[L296](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L296-L296)、[L297](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L297-L297)

</details>
