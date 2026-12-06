# `arp_ping_pkt_proc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`arp_ping_pkt_proc`](arp_ping_pkt_proc.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`arp_ping_pkt_proc`](arp_ping_pkt_proc.md)。

## 概要

把裝置 MAC 位址 `i_dev_mac_addr` 逐 host 埠打一拍成 `dev_mac_addr`，給 ARP / ICMP 回覆封包的 header 使用（回覆封包的來源 MAC 就是本裝置的 MAC）。打一拍是為了切斷從暫存器到 header 組裝的長路徑。其餘的封包判斷與回覆邏輯在本模組的子模組中。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `hdr_to_axis` | `hdr_axis_tuser` |
| ← | `其他（輸入埠）` | `i_dev_mac_addr` |
| ← | `u_axis_in_reg` | `in_arp_axis_tvalid` |

### 原始碼

**宣告**

```systemverilog
L51   logic                    in_axis_tvalid;
L52   logic  [AXI_DWIDTH-1:0]  in_axis_tdata;
L53   logic                    in_axis_tlast;
L54   logic  [W_USER-1:0]      in_axis_tuser;
L55   logic  [W_NUM_HOST-1:0]  host_idx;
L56   logic  [KEEP_WIDTH-1:0]  in_axis_tkeep;
L57   logic                    in_axis_tready;
L59   logic                    w_axis_tvalid;
L60   logic  [AXI_DWIDTH-1:0]  w_axis_tdata;
L61   logic                    w_axis_tlast;
L62   logic  [W_USER-1:0]      w_axis_tuser;
L63   logic  [KEEP_WIDTH-1:0]  w_axis_tkeep;
L64   logic                    w_axis_tready;
L66   logic                    in_arp_axis_tvalid;
L67   logic                    in_ping_axis_tvalid;
L68   logic                    in_lpb_axis_tvalid;
L70   logic                    inp_tvalid;
L85   logic [47:0] dev_mac_addr [NUM_HOST];
L105  logic [(HDR_BYTES*8)-1:0] hdr;
L106  logic [7:0]               hdr_array [HDR_BYTES];
L107  logic                     hdr_valid;
L108  logic                     hdr_done;
L109  logic                     axis_rx_tready;
L144  logic [(HDR_BYTES*8)-1:0] hdr_out_array;
L145  logic [15:0]              ping_chksum;
L146  logic [16:0]              ping_chksum_q;
L203  logic                  hdr_axis_tvalid;
L204  logic                  hdr_axis_tlast;
L205  logic [AXI_DWIDTH-1:0] hdr_axis_tdata;
L206  logic [KEEP_WIDTH-1:0] hdr_axis_tkeep;
L207  logic                  hdr_axis_tuser;
L208  logic                  hdr_axis_tready;
L233  logic hdr_active;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv)）

```systemverilog
L87   always_ff @(posedge i_pclk) begin
L88     for (int k=0; k<NUM_HOST; k++) begin
L89       dev_mac_addr[k]  <= i_dev_mac_addr[k];
L90     end
L91   end

L93   assign inp_tvalid = i_ping_axis_tvalid || i_arp_axis_tvalid || i_lpb_axis_tvalid;

L94   assign host_idx = i_axis_tuser[W_NUM_HOST-1:0];

L131  assign hdr_done   = (w_axis_tvalid && w_axis_tlast && w_axis_tready);

L136      assign hdr_array[m] = hdr[m*8+:8];

L150  assign hdr_out_array[00*8+:8]  = hdr_array[06];

L151  assign hdr_out_array[01*8+:8]  = hdr_array[07];

L152  assign hdr_out_array[02*8+:8]  = hdr_array[08];

L153  assign hdr_out_array[03*8+:8]  = hdr_array[09];

L154  assign hdr_out_array[04*8+:8]  = hdr_array[10];

L155  assign hdr_out_array[05*8+:8]  = hdr_array[11];

L156  assign hdr_out_array[06*8+:8]  = dev_mac_addr[host_idx][47:40];

L157  assign hdr_out_array[07*8+:8]  = dev_mac_addr[host_idx][39:32];

L158  assign hdr_out_array[08*8+:8]  = dev_mac_addr[host_idx][31:24];

L159  assign hdr_out_array[09*8+:8]  = dev_mac_addr[host_idx][23:16];

L160  assign hdr_out_array[10*8+:8]  = dev_mac_addr[host_idx][15:08];

L161  assign hdr_out_array[11*8+:8]  = dev_mac_addr[host_idx][07:00];

L162  assign hdr_out_array[12*8+:8]  = hdr_array[12];

L163  assign hdr_out_array[13*8+:8]  = hdr_array[13];

L164  assign hdr_out_array[14*8+:8]  = hdr_array[14];

L165  assign hdr_out_array[15*8+:8]  = hdr_array[15];

L166  assign hdr_out_array[16*8+:8]  = hdr_array[16];

L167  assign hdr_out_array[17*8+:8]  = hdr_array[17];

L168  assign hdr_out_array[18*8+:8]  = hdr_array[18];

L169  assign hdr_out_array[19*8+:8]  = hdr_array[19];

L170  assign hdr_out_array[20*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[20]      : 8'h00;

L171  assign hdr_out_array[21*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[21]      : 8'h02;

L172  assign hdr_out_array[22*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[22]      : dev_mac_addr[host_idx][47:40];

L173  assign hdr_out_array[23*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[23]      : dev_mac_addr[host_idx][39:32];

L174  assign hdr_out_array[24*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[24]      : dev_mac_addr[host_idx][31:24];

L175  assign hdr_out_array[25*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[25]      : dev_mac_addr[host_idx][23:16];

L176  assign hdr_out_array[26*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[30]      : dev_mac_addr[host_idx][15:08];

L177  assign hdr_out_array[27*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[31]      : dev_mac_addr[host_idx][07:00];

L178  assign hdr_out_array[28*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[32]      : hdr_array[38];

L179  assign hdr_out_array[29*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[33]      : hdr_array[39];

L180  assign hdr_out_array[30*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[26]      : hdr_array[40];

L181  assign hdr_out_array[31*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[27]      : hdr_array[41];

L182  assign hdr_out_array[32*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[28]      : hdr_array[22];

L183  assign hdr_out_array[33*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[29]      : hdr_array[23];

L184  assign hdr_out_array[34*8+:8]  = in_ping_axis_tvalid ? '0                 : in_lpb_axis_tvalid ? hdr_array[36] : hdr_array[24]; //Change the ICMP Type to "Response" = 0;

L185  assign hdr_out_array[35*8+:8]  = in_ping_axis_tvalid ? hdr_array[35]      : in_lpb_axis_tvalid ? hdr_array[37] : hdr_array[25];

L186  assign hdr_out_array[36*8+:8]  = in_ping_axis_tvalid ? ping_chksum[15:08] : in_lpb_axis_tvalid ? hdr_array[34] : hdr_array[26]; // Add (ping_hdr_i.chksum + 16'h0800);

L187  assign hdr_out_array[37*8+:8]  = in_ping_axis_tvalid ? ping_chksum[07:00] : in_lpb_axis_tvalid ? hdr_array[35] : hdr_array[27]; // Add (ping_hdr_i.chksum + 16'h0800);

L188  assign hdr_out_array[38*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[38]      : hdr_array[28];

L189  assign hdr_out_array[39*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[39]      : hdr_array[29];

L190  assign hdr_out_array[40*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[40]      : hdr_array[30];

L191  assign hdr_out_array[41*8+:8]  = (in_ping_axis_tvalid | in_lpb_axis_tvalid) ? hdr_array[41]      : hdr_array[31];

L193  always_ff @(posedge i_pclk) begin
L194    ping_chksum_q <= {hdr_array[36],hdr_array[37]} + 16'h0800;
L195    ping_chksum   <= ping_chksum_q[16] + ping_chksum_q[15:0];
L196  end

L235  always_ff @(posedge i_pclk) begin
L236    if (i_prst) begin
L237      hdr_active <= 1'b1;
L238    end
L239    else begin
L240      if (!hdr_active) begin
L241        hdr_active <= (in_axis_tlast && (in_axis_tvalid) && in_axis_tready);
L242      end
L243      else begin
L244        hdr_active <= !(hdr_axis_tlast && hdr_axis_tvalid && w_axis_tready && !in_axis_tlast);
L245      end
L246    end
L247  end

L250  assign w_axis_tvalid = (hdr_active) ? hdr_axis_tvalid                  : in_axis_tvalid;

L251  assign w_axis_tdata  = (hdr_active) ? hdr_axis_tdata                   : in_axis_tdata ;

L252  assign w_axis_tlast  = (hdr_active) ? (in_axis_tlast && hdr_axis_tlast) : in_axis_tlast ;

L253  assign w_axis_tuser  = in_axis_tuser;

L254  assign w_axis_tkeep  = (hdr_active) ? hdr_axis_tkeep                   : in_axis_tkeep ;

L256  assign hdr_axis_tready = w_axis_tready;

L257  assign in_axis_tready   = (hdr_active) ? ((!hdr_valid && !in_axis_tlast) || (hdr_axis_tlast && in_axis_tlast)) : w_axis_tready;
```

行號連結：[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L87-L91)、[L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L93-L93)、[L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L94-L94)、[L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L131-L131)、[L136](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L136-L136)、[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L150-L150)、[L151](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L151-L151)、[L152](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L152-L152)、[L153](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L153-L153)、[L154](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L154-L154)、[L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L155-L155)、[L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L156-L156)、[L157](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L157-L157)、[L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L158-L158)、[L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L159-L159)、[L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L160-L160)、[L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L161-L161)、[L162](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L162-L162)、[L163](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L163-L163)、[L164](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L164-L164)、[L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L165-L165)、[L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L166-L166)、[L167](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L167-L167)、[L168](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L168-L168)、[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L169-L169)、[L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L170-L170)、[L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L171-L171)、[L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L172-L172)、[L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L173-L173)、[L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L174-L174)、[L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L175-L175)、[L176](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L176-L176)、[L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L177-L177)、[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L178-L178)、[L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L179-L179)、[L180](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L180-L180)、[L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L181-L181)、[L182](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L182-L182)、[L183](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L183-L183)、[L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L184-L184)

</details>
