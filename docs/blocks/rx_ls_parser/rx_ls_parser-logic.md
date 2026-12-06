# `rx_ls_parser`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`rx_ls_parser`](README.md)。

## 概要

低速（控制面）回覆封包共用一條輸出路徑，這裡做三件事。(1) 每個產生回覆的子模組（ECB、BOOTP、事件中斷）各自提供目的 host IP 與 payload 長度，依目前送出的來源 `out_axis_idx` 選一組（`hif_ip_addr`、`hdr_pld_len`）給 `u_axis_hdr` 組 IP / UDP header；ARP / ping 回覆自己帶完整 header，所以這兩項填 0。(2) 組好的封包經 `u_axis_buffer` 緩衝後，依封包附帶的 host 索引 `wout_axis_thost_idx` 只把 `tvalid` 送到那一個 host 埠的 `o_axis_tvalid[i]`，並把該埠的 `tready` 接回——資料匯流排對所有埠共用，以 valid 選埠。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `ecb_rdwr_ctrl_inst` | `host_ip_addr`、`pld_len` |
| ← | `u_bootp` | `host_ip_addr`、`pld_len` |
| ← | `u_evt_int` | `host_ip_addr`、`pld_len` |
| ← | `u_axis_buffer` | `wout_axis_thost_idx`、`wout_axis_tvalid` |
| → | `o_axis_*（輸出埠）` | `o_axis_tvalid` |

### 原始碼

**宣告**

```systemverilog
L113  logic [NUM_LS_TX_INST-1:0]         lso_axis_tvalid;
L114  logic [NUM_LS_TX_INST-1:0]         lso_axis_tlast ;
L115  logic [AXI_LS_DWIDTH-1:0]          lso_axis_tdata  [NUM_LS_TX_INST];
L116  logic [KEEP_LS_WIDTH-1:0]          lso_axis_tkeep  [NUM_LS_TX_INST];
L117  logic [AXI_UWIDTH+W_NUM_HOST-1 :0] lso_axis_tuser  [NUM_LS_TX_INST];
L118  logic [NUM_LS_TX_INST-1:0]         lso_axis_tready;
L121  logic   [47:0]   host_mac_addr     [NUM_LS_TX_INST];
L122  logic   [31:0]   host_ip_addr      [NUM_LS_TX_INST];
L123  logic   [15:0]   host_udp_port     [NUM_LS_TX_INST];
L124  logic   [15:0]   dev_udp_port      [NUM_LS_TX_INST];
L125  logic   [15:0]   pld_len           [NUM_LS_TX_INST];
L132  logic [NUM_LS_RX_INST-1:0]    lsi_axis_tvalid;
L133  logic                         lsi_axis_tlast ;
L134  logic [AXI_LS_DWIDTH-1:0]     lsi_axis_tdata;
L135  logic [KEEP_LS_WIDTH-1:0]     lsi_axis_tkeep;
L136  logic [W_NUM_HOST-1 :0]       lsi_axis_tuser;
L137  logic [NUM_LS_RX_INST-1:0]    lsi_axis_tready;
L139  logic                                 w_lsi_axis_tready;
L140  logic [AXI_UWIDTH+NUM_LS_RX_INST-1:0] w_lsi_axis_tuser;
L141  logic                                 w_lsi_axis_tvalid;
L143  logic [AXI_UWIDTH-1:0]        lsi_axis_vlan;
L176  logic arp_ping_axis_tready;
L217  logic                     ecb_is_roce;
L345  logic                              out_axis_tvalid;
L346  logic                              out_axis_tlast;
L347  logic [AXI_LS_DWIDTH-1:0]          out_axis_tdata;
L348  logic [KEEP_LS_WIDTH-1:0]          out_axis_tkeep;
L349  logic [1:0]                        out_axis_idx;
L350  logic [AXI_UWIDTH+W_NUM_HOST-1:0]  out_axis_tuser;
L351  logic [W_NUM_HOST-1:0]             out_axis_thost_idx;
L352  logic                              out_axis_tready;
L353  logic                              w_out_axis_tready;
L354  logic                              hdr_crc;
L355  logic                              hdr_out_crc;
L388  logic [47:0] hif_mac_addr;
L389  logic [31:0] hif_ip_addr;
L390  logic [15:0] hif_udp_port;
L391  logic [47:0] hdr_dev_mac_addr;
L392  logic [31:0] hdr_dev_ip_addr;
L393  logic [15:0] hdr_dev_udp_port;
L394  logic [15:0] hdr_pld_len;
L412  logic [15:0] udp_len;
L413  logic [15:0] udp_chksum;
L419  logic [ 3:0] ipv4_version;
L420  logic [ 3:0] ipv4_ihl;
L421  logic [ 5:0] ipv4_dscp;
L422  logic [ 1:0] ipv4_ecn;
L423  logic [15:0] ipv4_len;
L424  logic [15:0] ipv4_id;
L425  logic [ 2:0] ipv4_flag;
L426  logic [12:0] ipv4_offset;
L427  logic [ 7:0] ipv4_ttl;
L428  logic [ 7:0] ipv4_protocol;
L429  logic [15:0] ipv4_chksum;
L430  logic [31:0] ipv4_src_addr;
L431  logic [31:0] ipv4_dst_addr;
L448  logic [15:0] eth_type;
L452  logic [HEADER_WIDTH-1:0] header;
L453  logic [HEADER_WIDTH-1:0] header_be;
L474  logic [2:0] ipv4_chksum_state;
L475  logic       w_out_axis_tvalid;
L499  logic [18:0] ipv4_chksum_calc [6];
L520  logic                             hdr_axis_tvalid;
L521  logic                             hdr_axis_tlast;
L522  logic [AXI_LS_DWIDTH-1:0]         hdr_axis_tdata;
L523  logic [KEEP_LS_WIDTH-1:0]         hdr_axis_tkeep;
L524  logic [W_NUM_HOST+AXI_UWIDTH-1:0] hdr_axis_tuser;
L525  logic                             hdr_axis_tready;
L526  logic                             hdr_en;
L557    logic                     crc_axis_tvalid;
L558    logic                     crc_axis_tlast;
L559    logic [AXI_LS_DWIDTH-1:0] crc_axis_tdata;
L560    logic [KEEP_LS_WIDTH-1:0] crc_axis_tkeep;
L561    logic [W_NUM_HOST+AXI_UWIDTH-1:0] crc_axis_tuser;
L562    logic                     crc_axis_tready;
L590  logic                         wout_axis_tvalid;
L591  logic [W_NUM_HOST-1:0]        wout_axis_thost_idx ;
L592  logic [AXI_UWIDTH-1:0]        wout_axis_tuser;
L593  logic                         wout_axis_tready;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv)）

```systemverilog
L169  assign lsi_axis_vlan     = w_lsi_axis_tuser[AXI_UWIDTH+NUM_LS_RX_INST-1:NUM_LS_RX_INST];

L170  assign lsi_axis_tvalid   = (w_lsi_axis_tvalid) ? w_lsi_axis_tuser[NUM_LS_RX_INST-1:0] : '0;

L171  assign w_lsi_axis_tready = |(w_lsi_axis_tuser[NUM_LS_RX_INST-1:0] & lsi_axis_tready);

L203  assign lsi_axis_tready [PING_RX_IDX]     = arp_ping_axis_tready;

L204  assign lsi_axis_tready [ARP_RX_IDX]      = arp_ping_axis_tready;

L205  assign lsi_axis_tready [LOOPBACK_RX_IDX] = arp_ping_axis_tready;

L207  assign host_mac_addr[ARP_PING_TX_IDX] = '0;

L208  assign host_ip_addr [ARP_PING_TX_IDX] = '0;

L209  assign host_udp_port[ARP_PING_TX_IDX] = '0;

L210  assign dev_udp_port [ARP_PING_TX_IDX] = '0;

L211  assign pld_len      [ARP_PING_TX_IDX] = '0;

L381  assign out_axis_thost_idx = out_axis_tuser[W_NUM_HOST-1:0];

L382  assign hdr_crc = (out_axis_idx == ECB_TX_IDX) ? ecb_is_roce : '0;

L397  assign hif_mac_addr      = host_mac_addr [out_axis_idx];

L398  assign hif_ip_addr       = host_ip_addr  [out_axis_idx];

L399  assign hif_udp_port      = host_udp_port [out_axis_idx];

L400  assign hdr_pld_len       = pld_len [out_axis_idx];

L401  assign hdr_dev_mac_addr = i_dev_mac_addr[out_axis_thost_idx];

L402  assign hdr_dev_ip_addr  = o_dev_ip_addr[out_axis_thost_idx];

L403  assign hdr_dev_udp_port = dev_udp_port [out_axis_idx];

L415  assign udp_len    = hdr_pld_len + 8;

L416  assign udp_chksum = 16'h0; // set to 0 if unused

L433  assign ipv4_version  = 4'h4;

L434  assign ipv4_ihl      = 4'h5;

L435  assign ipv4_dscp     = 6'h0;

L436  assign ipv4_ecn      = 2'h0;

L437  assign ipv4_len      = udp_len + 20;

L438  assign ipv4_id       = 16'h0000;

L439  assign ipv4_flag     = 3'h2;

L440  assign ipv4_offset   = 13'h0;

L441  assign ipv4_ttl      = 8'h40;

L442  assign ipv4_protocol = 8'h11;

L443  assign ipv4_src_addr = hdr_dev_ip_addr;

L444  assign ipv4_dst_addr = hif_ip_addr;

L450  assign eth_type     = 16'h0800; // IPv4 EtherType

L455  assign header = { // Ethernet Header 14 Bytes
L456                    hif_mac_addr, hdr_dev_mac_addr, eth_type,
L457                    // IPv4 Header 20 Bytes
L458                    ipv4_version, ipv4_ihl, ipv4_dscp, ipv4_ecn, ipv4_len,
L459                    ipv4_id, ipv4_flag, ipv4_offset,
L460                    ipv4_ttl, ipv4_protocol, ipv4_chksum,
L461                    ipv4_src_addr,
L462                    ipv4_dst_addr,
L463                    // UDP Header 8 bytes
L464                    hdr_dev_udp_port, hif_udp_port, udp_len, udp_chksum};

L469      assign header_be[j*8+:8] = header[(HEADER_WIDTH/8-1-j)*8+:8];

L477  always_ff @(posedge i_pclk) begin
L478    if (i_prst) begin
L479      ipv4_chksum_state <= '0;
L480    end
L481    else begin
L482      if (out_axis_tvalid) begin
L483        if (ipv4_chksum_state[2]) begin
L484          ipv4_chksum_state <= (out_axis_tlast && out_axis_tready) ? '0 : ipv4_chksum_state;
L485        end
L486        else begin
L487          ipv4_chksum_state <= ipv4_chksum_state + 1;
L488        end
L489      end
L490      else begin
L491        ipv4_chksum_state <= ipv4_chksum_state;
L492      end
L493    end
L494  end

L496  assign w_out_axis_tvalid = ipv4_chksum_state[2] && out_axis_tvalid;

L497  assign w_out_axis_tready = ipv4_chksum_state[2] && out_axis_tready;

L501  always_ff @(posedge i_pclk) begin
L502    // C0
L503    ipv4_chksum_calc[0] <= ipv4_src_addr[31:16] + ipv4_src_addr[15: 0];
L504    ipv4_chksum_calc[1] <= 16'hC52D            + hdr_pld_len;
L505    ipv4_chksum_calc[2] <= ipv4_dst_addr[15:0] + ipv4_dst_addr[31:16];
L506    // C1
L507    ipv4_chksum_calc[3] <= ipv4_chksum_calc[0] + ipv4_chksum_calc[1];
L508    // C2
L509    ipv4_chksum_calc[4] <= ipv4_chksum_calc[2] + ipv4_chksum_calc[3];
L510    // C3
L511    ipv4_chksum_calc[5] <= ipv4_chksum_calc[4][15:0] + ipv4_chksum_calc[4][18:16];
L512  end

L514  assign ipv4_chksum = ~(ipv4_chksum_calc[5][15:0] + ipv4_chksum_calc[5][16]);

L551  assign hdr_en = (out_axis_idx != ARP_PING_TX_IDX);

L626  always_comb begin
L627    o_axis_tvalid = '{default:0};
L628    wout_axis_tready = '0;
L629    for (i=0;i<NUM_HOST;i=i+1) begin
L630      if ((i == wout_axis_thost_idx)) begin
L631        o_axis_tvalid[i] = wout_axis_tvalid;
L632        wout_axis_tready = i_axis_tready[i];
L633      end
L634    end
L635  end

L637  assign o_axis_tuser = wout_axis_tuser;
```

行號連結：[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L169-L169)、[L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L170-L170)、[L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L171-L171)、[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L203-L203)、[L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L204-L204)、[L205](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L205-L205)、[L207](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L207-L207)、[L208](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L208-L208)、[L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L209-L209)、[L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L210-L210)、[L211](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L211-L211)、[L381](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L381-L381)、[L382](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L382-L382)、[L397](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L397-L397)、[L398](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L398-L398)、[L399](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L399-L399)、[L400](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L400-L400)、[L401](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L401-L401)、[L402](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L402-L402)、[L403](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L403-L403)、[L415](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L415-L415)、[L416](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L416-L416)、[L433](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L433-L433)、[L434](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L434-L434)、[L435](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L435-L435)、[L436](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L436-L436)、[L437](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L437-L437)、[L438](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L438-L438)、[L439](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L439-L439)、[L440](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L440-L440)、[L441](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L441-L441)、[L442](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L442-L442)、[L443](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L443-L443)、[L444](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L444-L444)、[L450](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L450-L450)、[L455](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L455-L464)、[L469](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L469-L469)、[L477](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L477-L494)、[L496](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L496-L496)、[L497](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L497-L497)

</details>
