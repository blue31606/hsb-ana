# `ctrl_bus_evt_int`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`ctrl_bus_evt_int`](ctrl_bus_evt_int.md)。

## 概要

把外部事件訊號（GPIO 等）轉成送給 host 的中斷封包。`evt_vec_sync` 是經過 glitch filter 同步後的事件向量；每個 bit 依設定只偵測上升沿、下降沿或兩者（`rising_mask` / `falling_mask`），偵測到時拉一拍 `int_det` 並把 `int_active` 設起——在軟體清除（`clear_event_mask` 的上升沿）之前同一個 bit 不會重複觸發。有任何事件且 FIFO 未滿就把事件向量寫進 `u_ctrl_evt_fifo`；`int_det & apb_interrupt_en` 另外送給 APB 中斷。讀出狀態機：FIFO 不空時讀一筆（IDLE → TRIG），觸發 `int_to_axis` 送出一個 18 byte 的事件封包，依序對每個 host 埠各送一次（XFER 等送完再換下一埠），全部送完回 IDLE。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `int_to_axis` | `axis_is_busy` |
| ← | `u_ctrl_evt_fifo` | `evt_fifo_aempty`、`evt_fifo_afull`、`evt_fifo_empty`、`evt_fifo_full`、`evt_fifo_over`、`evt_fifo_rdval`、`evt_fifo_under` |
| ← | `data_glitch_filter` | `evt_vec_sync` |
| → | `u_ctrl_evt_fifo` | `evt_fifo_rden` |
| → | `int_det_sync_inst` | `int_det_apb` |
| → | `其他（輸出埠）` | `o_pld_len` |
| → | `int_to_axis` | `trigger` |

### 原始碼

**宣告**

```systemverilog
L60   logic [W_NUM_HOST-1:0] host_idx;
L63   logic sw_event;
L64   logic fsm_timeout;
L65   logic fsm_error;
L66   logic fsm_evt;
L81   logic [W_EVENT-1:0]    evt_vec_sync;
L82   logic [W_EVENT-1:0]    w_evt_vec;
L102  logic [31:0] ctrl_reg [ctrl_evt_nctrl];
L103  logic [31:0] stat_reg [ctrl_evt_nstat];
L123  logic [W_EVENT-1:0]  falling_mask;
L124  logic [W_EVENT-1:0]  rising_mask;
L125  logic [W_EVENT-1:0]  clear_event_mask;
L126  logic [W_EVENT-1:0]  clear_event_mask_q;
L127  logic [W_EVENT-1:0]  int_active;
L128  logic [31:0]         apb_interrupt_en;
L129  logic [23:0]         timeout;
L130  logic                fsm_timeout_sync;
L131  logic                fsm_error_sync;
L133  logic [W_EVENT_IDX-1:0]  evt_vec_timeout;
L134  logic [W_EVENT_IDX-1:0]  evt_vec_timeout_sync;
L153  logic        vlan_en;
L154  logic [15:0] vlan_tag;
L185  logic  [W_EVENT-1:0] int_det;
L186  logic  [W_EVENT-1:0] evt_vec_q;
L187  logic  [W_EVENT-1:0] int_det_apb;
L234  logic [23:0]        timeout_sync;
L235  logic [W_EVENT-1:0] int_det_sync;
L292  logic              evt_fifo_wren;
L293  logic [W_FIFO-1:0] evt_fifo_wrdata;
L294  logic              evt_fifo_full;
L295  logic              evt_fifo_afull;
L296  logic              evt_fifo_over;
L297  logic              evt_fifo_rden;
L298  logic [W_FIFO-1:0] evt_fifo_rddata;
L299  logic              evt_fifo_rdval;
L300  logic              evt_fifo_empty;
L301  logic              evt_fifo_aempty;
L302  logic              evt_fifo_under;
L304  logic                 trigger;
L305  logic                 axis_is_busy;
L306  logic [W_FIFO+16-1:0] axis_data;
L307  logic [W_FIFO+16-1:0] axis_data_be;
L341  logic        ptp_fifo_wren;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv)）

```systemverilog
L68   always_ff @(posedge aclk) begin
L69     if (arst) begin
L70       fsm_evt <= '0;
L71     end
L72     else begin
L73       fsm_evt <= fsm_timeout || fsm_error;
L74     end
L75   end

L84   assign w_evt_vec[1:0]  = evt_vec[1:0];

L85   assign w_evt_vec[2]    = sw_event;

L86   assign w_evt_vec[3]    = fsm_evt;

L87   assign w_evt_vec[31:4] = evt_vec[31:4];

L137  assign o_pld_len = 18;

L140  assign o_host_mac_addr = {ctrl_reg[ctrl_evt_host_mac_addr_hi][15:0], ctrl_reg[ctrl_evt_host_mac_addr_lo]};

L141  assign o_host_ip_addr  =  ctrl_reg[ctrl_evt_host_ip_addr];

L142  assign o_host_udp_port =  ctrl_reg[ctrl_evt_host_udp_port];

L143  assign o_dev_udp_port  =  ctrl_reg[ctrl_evt_dev_udp_port];

L145  assign falling_mask = ctrl_reg[ctrl_evt_falling];

L146  assign rising_mask = ctrl_reg[ctrl_evt_rising];

L147  assign clear_event_mask = ctrl_reg[ctrl_evt_clear];

L148  assign timeout = ctrl_reg[ctrl_evt_apb_timeout][23:0];

L150  assign apb_interrupt_en = ctrl_reg[ctrl_evt_apb_interrupt_en];

L151  assign sw_event = ctrl_reg[ctrl_evt_sw_event][0];

L156  assign vlan_en  = ctrl_reg[ctrl_evt_vlan][16];

L157  assign vlan_tag = ctrl_reg[ctrl_evt_vlan][15:0];

L159  assign stat_reg[0] = int_active[31:0];

L160  assign stat_reg[1][W_EVENT_IDX-1:0] = evt_vec_timeout_sync;

L161  assign stat_reg[1][31:28] = {2'b0, fsm_timeout_sync, fsm_error_sync};

L162  assign stat_reg[1][27:5] = '0;

L191  always_ff @(posedge pclk) begin
L192    if (rst) begin
L193      evt_vec_q               <= '0;
L194      int_det                 <= '0;
L195      int_active              <= '0;
L196      clear_event_mask_q      <= '0;
L197      int_det_apb             <= '0;
L198    end
L199    else begin
L200      evt_vec_q               <= evt_vec_sync;
L201      clear_event_mask_q      <= clear_event_mask;
L202      int_det_apb             <= int_det & apb_interrupt_en;
L203      for (i=0;i<W_EVENT;i=i+1) begin
L204        if (!int_active[i]) begin
L205          if (rising_mask[i] && falling_mask[i]) begin
L206            int_det[i]    <= (evt_vec_sync[i] != evt_vec_q[i]);
L207            int_active[i] <= (evt_vec_sync[i] != evt_vec_q[i]);
L208          end
L209          else if (rising_mask[i]) begin
L210            int_det[i]    <= (evt_vec_sync[i] && !evt_vec_q[i]);
L211            int_active[i] <= (evt_vec_sync[i] && !evt_vec_q[i]);
L212          end
L213          else if (falling_mask[i]) begin
L214            int_det[i]    <= (!evt_vec_sync[i] && evt_vec_q[i]);
L215            int_active[i] <= (!evt_vec_sync[i] && evt_vec_q[i]);
L216          end
L217          else begin
L218            int_det[i]    <= '0;
L219            int_active[i] <= int_active[i];
L220          end
L221        end
L222        else begin
L223          int_det[i]    <= '0;
L224          int_active[i] <= (clear_event_mask[i] && !clear_event_mask_q[i]) ? '0 : int_active[i];
L225        end
L226      end
L227    end
L228  end

L330  assign evt_fifo_wren        = |int_det && ~evt_fifo_full;

L331  assign evt_fifo_wrdata      = {int_active, evt_vec_q,i_ptp[63:0]};

L337      assign axis_data_be[k*8+:8] = axis_data[((W_FIFO+16)/8-1-k)*8+:8];

L342  assign ptp_fifo_wren = evt_fifo_wren;

L349  always_ff @(posedge pclk) begin
L350    if (rst) begin
L351      evt_state               <= IDLE;
L352      host_idx                <= '0;
L353      evt_fifo_rden           <= 0;
L354    end
L355    else begin
L356      case(evt_state)
L357        IDLE:   begin
L358          evt_state     <= (!evt_fifo_empty && !evt_fifo_rden) ? TRIG : IDLE;
L359          evt_fifo_rden <= (!evt_fifo_empty && !evt_fifo_rden);
L360        end
L361        TRIG: begin
L362          evt_state     <= XFER;
L363          evt_fifo_rden <= '0;
L364        end
L365        XFER: begin
L366          if (!axis_is_busy) begin
L367            if (host_idx < (NUM_HOST-1)) begin
L368              evt_state    <= TRIG;
L369              host_idx     <= host_idx + 1'b1;
L370            end
L371            else begin
L372              evt_state <= IDLE;
L373              host_idx  <= '0;
L374            end
L375          end
L376        end
L377        default: begin
L378          evt_state    <= IDLE;
L379        end
L380      endcase
L381    end
L382  end

L409  assign trigger = (evt_state == TRIG);

L410  assign axis_data = {evt_fifo_rddata[W_FIFO-1:64],16'h0,evt_fifo_rddata[63:0]};

L411  assign o_int_axis_tx_tuser[W_NUM_HOST-1:0]               = host_idx;

L412  assign o_int_axis_tx_tuser[W_NUM_HOST+16:W_NUM_HOST]    = {vlan_en, vlan_tag};
```

行號連結：[L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L68-L75)、[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L84-L84)、[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L85-L85)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L86-L86)、[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L87-L87)、[L137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L137-L137)、[L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L140-L140)、[L141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L141-L141)、[L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L142-L142)、[L143](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L143-L143)、[L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L145-L145)、[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L146-L146)、[L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L147-L147)、[L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L148-L148)、[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L150-L150)、[L151](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L151-L151)、[L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L156-L156)、[L157](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L157-L157)、[L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L159-L159)、[L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L160-L160)、[L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L161-L161)、[L162](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L162-L162)、[L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L191-L228)、[L330](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L330-L330)、[L331](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L331-L331)、[L337](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L337-L337)、[L342](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L342-L342)、[L349](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L349-L382)、[L409](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L409-L409)、[L410](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L410-L410)、[L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L411-L411)、[L412](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L412-L412)

</details>
