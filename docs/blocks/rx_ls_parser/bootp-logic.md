# `bootp`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`bootp`](bootp.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`bootp`](bootp.md)。

## 概要

開機時主動宣告自己、並取得 IP 位址。狀態機：`i_init` 後進 BOOTP_REQ，觸發 `bootp_to_axis`（以及帶廠商資訊的 `bootp_vend_to_axis`）送出一個 BOOTP request，依序對每個 host 埠各送一次（`out_host_idx` 輪流）；BOOTP_WAIT 等送完；所有埠都送過後在 BOOTP_RPT 等待，直到 PTP 同步事件（`ptp_sync_vld`，約每秒一次）才再送一輪，同時 `psn` 加一——所以 BOOTP request 也充當週期性的廣播宣告。request 內容（`axis_data`）包含裝置 MAC、目前 IP、每個埠的封包計數 `pkt_cnt` 等。IP 位址 `ciaddr` 的來源：收到 BOOTP reply（opcode 2）時採用 reply 中的 ciaddr；或 EEPROM 讀到有效 IP 時（上升沿），各埠取 EEPROM IP 加上埠號。輸出的 host MAC / IP 固定為全 1（廣播），UDP port 固定 12267 / 12268，payload 長度固定 0x12C。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `bootp_to_axis` | `axis_is_busy`、`axis_tuser` |
| ← | `bootp_vend_to_axis` | `axis_vend_is_busy`、`axis_vend_tuser` |
| ← | `axis_to_ciaddr` | `bootp_hdr`、`bootp_hdr_valid` |
| ← | `i_axis_*（輸入埠）` | `i_axis_tuser` |
| ← | `其他（輸入埠）` | `i_dev_mac_addr`、`i_eeprom_ip_addr`、`i_eeprom_ip_addr_vld`、`i_init`、`i_pkt_inc` |
| ← | `u_ctrl_cdc_apb` | `ptp_sync_vld` |
| → | `bootp_to_axis` | `axis_data`、`trigger` |
| → | `o_axis_*（輸出埠）` | `o_axis_tuser` |
| → | `其他（輸出埠）` | `o_dev_ip_addr`、`o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port`、`o_pld_len` |

### 原始碼

**宣告**

```systemverilog
L65   logic [W_NUM_HOST-1:0] inp_host_idx;
L67   logic [W_NUM_HOST-1:0] out_host_idx;
L69   logic [47:0]  dev_mac_addr [NUM_HOST];
L70   logic [31:0]  r_eeprom_ip_addr [NUM_HOST];
L71   logic         bootp_done;
L72   logic [79:0]  ptp_sync;
L78   logic [15:0] pld /* synthesis syn_keep=1 */;
L82   logic [63:0]  bootp_req [5];
L83   logic [31:0]  ciaddr [NUM_HOST];
L84   logic [271:0] axis_data;
L85   logic         axis_is_busy;
L86   logic         axis_vend_is_busy;
L87   logic         trigger;
L88   logic [6:0]   pps_cnt;
L89   logic         ptp_sync_vld;
L90   logic [15:0]  psn;
L91   logic         eeprom_ip_addr_vld_ff;
L92   logic         eeprom_ip_addr_vld_posedge;
L107  logic [47:0] chaddr [NUM_HOST];
L127  logic [23:0] pkt_cnt [NUM_HOST];
L172  logic [31:0] ip_addr [NUM_HOST];
L175      logic [31:0] ip_default;
L183  logic [31:0] eeprom_ip_addr [NUM_HOST];
L192  logic [7:0] eth_port;
L195  logic [31:0] xid;
L199  logic [31:0] dev_id;
L200  logic [31:0] ID;
L210  logic [79:0] ptp_be;
L217  logic [15:0] time_sec;
L221  logic [15:0] psn_be;
L229  logic [127:0] uuid_be;
L305  logic                  axis_tvalid;
L306  logic [AXI_DWIDTH-1:0] axis_tdata;
L307  logic                  axis_tlast;
L308  logic [KEEP_WIDTH-1:0] axis_tkeep;
L309  logic                  axis_tuser;
L311  logic                  axis_vend_tvalid;
L312  logic [AXI_DWIDTH-1:0] axis_vend_tdata;
L313  logic                  axis_vend_tlast;
L314  logic [KEEP_WIDTH-1:0] axis_vend_tkeep;
L315  logic                  axis_vend_tuser;
L339  logic [7:0] tag_len;
L342  logic [BOOTP_VEND_PREFIX_BYTES*8-1:0] bootp_vend_prefix;
L357  logic [23:0] pkt_cnt_be;
L360  logic [BOOTP_VEND_DATA_WIDTH-1:0] bootp_vend_data;
L361  logic [7:0] hsb_stat_sync;
L414  logic                bootp_check;
L415  logic [ 8:0]         bootp_byte;
L416  logic [ 7:0]         bootp_opcode;
L417  logic                bootp_valid;
L418  logic [31:0]         bootp_ciaddr;
L419  logic [495:0]        bootp_hdr;
L420  logic                bootp_hdr_valid;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv)）

```systemverilog
L66   assign inp_host_idx = i_axis_tuser;

L94   always_ff @(posedge i_clk) begin
L95     if (i_rst) begin
L96       eeprom_ip_addr_vld_ff <= 1'b0;
L97       pld                   <= '0;
L98     end
L99     else begin
L100      eeprom_ip_addr_vld_ff <= i_eeprom_ip_addr_vld;
L101      pld                   <= 16'h12C;
L102    end
L103  end

L104  assign eeprom_ip_addr_vld_posedge = i_eeprom_ip_addr_vld && !eeprom_ip_addr_vld_ff;

L109  always_ff @(posedge i_clk) begin
L110    for (int k=0; k<NUM_HOST; k++) begin
L111      r_eeprom_ip_addr[k][31:8] <= i_eeprom_ip_addr[31:8];
L112      r_eeprom_ip_addr[k][7:0]  <= i_eeprom_ip_addr[7:0] + k;
L113    end
L114  end

L116  always_comb begin
L117    for (int k=0; k<NUM_HOST; k++) begin
L118      dev_mac_addr[k] = i_dev_mac_addr[k];
L119    end
L120  end

L131      always_ff @(posedge i_clk) begin
L132        if (i_rst) begin
L133          pkt_cnt[m] <= '0;
L134        end
L135        else begin
L136          pkt_cnt[m] <= i_pkt_inc[m] ? pkt_cnt[m] + 1'b1 : pkt_cnt[m];
L137        end
L138      end

L166        assign chaddr[j][i*8+:8] = dev_mac_addr[j][(MAC_BYTE-1-i)*8+:8];

L176      assign ip_default = IP_DEFAULT + j;

L178        assign ip_addr[j][i*8+:8] = ip_default[(IP_BYTE-1-i)*8+:8];

L187        assign eeprom_ip_addr[i][j*8+:8] = r_eeprom_ip_addr[i][(IP_BYTE-1-j)*8+:8];

L193  assign      eth_port = out_host_idx;

L196  assign       xid = 32'd0;

L201  assign ID = out_host_idx;

L205      assign dev_id[i*8+:8] = ID[(ID_BYTE-1-i)*8+:8];

L213      assign ptp_be[i*8+:8] = ptp_sync[(PTP_BYTE-1-i)*8+:8];

L218  assign time_sec = ptp_be[32+:16];

L224      assign psn_be[i*8+:8] = psn[(PSN_BYTE-1-i)*8+:8];

L232      assign uuid_be[i*8+:8] = UUID[(UUID_BYTE-1-i)*8+:8];

L236  assign bootp_req = '{
L237  // 7-4     3     2     1     0
L238  // xid     hops  hlen  htype opcode
L239    {dev_id,    8'h0, 8'h6, 8'h1, 8'h1},
L240  // 15-12   11-10     9-8
L241  // ciaddr  flags     secs
L242    {ciaddr[out_host_idx], 16'h0100, time_sec},
L243  // 23-20  19-16
L244  // siaddr yiaddr
L245    {32'h0, 32'h0},
L246  // 31-28         27-24
L247  // chaddr        giaddr
L248    {chaddr[out_host_idx][31:0], 32'h0},
L249  // 39-34  33-32
L250  // chaddrpad    chaddr
L251    {48'h0,      chaddr[out_host_idx][47:32]}
L252  };

L255  assign axis_data = {bootp_req[4][15:0],bootp_req[3],bootp_req[2],bootp_req[1],bootp_req[0]};

L258  always_ff @(posedge i_clk) begin
L259    if (i_rst) begin
L260      state         <= IDLE;
L261      pps_cnt       <= 0;
L262      psn           <= 0;
L263      trigger       <= 0;
L264      out_host_idx  <= '0;
L265      bootp_done    <= '0;
L266    end
L267    else begin
L268      case (state)
L269        IDLE: begin
L270          if (i_init) begin
L271            state       <= BOOTP_REQ;
L272          end
L273        end
L274        BOOTP_REQ: begin
L275          trigger      <= 1'b1;
L276          bootp_done   <= (out_host_idx >= (NUM_HOST-1));
L277          state        <= BOOTP_WAIT;
L278        end
L279        BOOTP_WAIT: begin
L280          trigger        <= 1'b0;
L281          if (!axis_is_busy && !axis_vend_is_busy && !trigger) begin
L282            state        <= BOOTP_RPT;
L283            out_host_idx <= (out_host_idx >= (NUM_HOST-1)) ? '0 : out_host_idx + 1'b1;
L284            if (bootp_done) begin
L285              psn <= psn + 1'b1;;
L286            end
L287          end
L288        end
L289        BOOTP_RPT: begin
L290          trigger <= 1'b0;
L291          if (ptp_sync_vld || (!bootp_done)) begin
L292            state        <= BOOTP_REQ;
L293            bootp_done   <= '0;
L294          end
L295        end
L296        default: begin
L297          state <= IDLE;
L298        end
L299      endcase
L300  
L301    end
L302  end

L340  assign tag_len = 1 + PSN_BYTE + PTP_BYTE + ENUM_DWIDTH/8 + BOOTP_VEND_PREFIX_BYTES-2;

L344  assign bootp_vend_prefix = {
L345    8'h02,  // Enum Version
L346    eth_port,
L347    8'h41,  // "A"
L348    8'h44,  // "D"
L349    8'h56,  // "V"
L350    8'h4E,  // "N"
L351    tag_len,// LENGTH
L352    8'hE0   // TAG
L353  };

L358  assign pkt_cnt_be = {pkt_cnt[out_host_idx][7:0],pkt_cnt[out_host_idx][15:8],pkt_cnt[out_host_idx][23:16]};

L373  assign bootp_vend_data = {
L374    hsb_stat_sync, psn_be, ptp_be, i_enum_data[ENUM_DWIDTH-1:176],8'h0,pkt_cnt_be, uuid_be, i_backward_compat_rev, bootp_vend_prefix
L375  };

L396  assign o_axis_tvalid = axis_tvalid | axis_vend_tvalid;

L397  assign o_axis_tdata  = axis_tdata  | axis_vend_tdata;

L398  assign o_axis_tlast  =               axis_vend_tlast;

L399  assign o_axis_tuser[W_NUM_HOST-1:0]           = out_host_idx;

L400  assign o_axis_tuser[16+W_NUM_HOST:W_NUM_HOST] = 'd0;

L401  assign o_axis_tkeep  = axis_tkeep  | axis_vend_tkeep;

L402  assign o_pld_len     = pld;

L422  assign o_axis_tready = 1'b1;

L443  always_ff @(posedge i_clk) begin
L444    if (i_rst) begin
L445      bootp_check     <= '0;
L446      bootp_byte      <= '0;
L447      bootp_opcode    <= '0;
L448      bootp_ciaddr    <= '0;
L449      bootp_valid     <= '0;
L450      ciaddr          <= ip_addr;
L451    end
L452    else begin
L453      // Latch BOOTP response opcode
L454      if (bootp_hdr_valid) begin
L455        bootp_opcode <= bootp_hdr[343:336];
L456      end
L457      // Latch BOOTP response ciaddr
L458      if (bootp_hdr_valid && (bootp_hdr[343:336] == 8'h2)) begin
L459        ciaddr[inp_host_idx]      <= bootp_hdr[495:464];
L460      end
L461      else if (eeprom_ip_addr_vld_posedge) begin
L462        for (int k=0; k<NUM_HOST; k++) begin
L463          ciaddr[k]      <= eeprom_ip_addr[k];
L464        end
L465      end
L466    end
L467  end

L470  assign o_host_mac_addr = '{default:1};

L471  assign o_host_ip_addr  = '{default:1};

L472  assign o_host_udp_port = 16'd12267;

L473  assign o_dev_udp_port  = 16'd12268;

L477      assign o_dev_ip_addr[i]  = {ciaddr[i][7:0], ciaddr[i][15:8], ciaddr[i][23:16], ciaddr[i][31:24]};
```

行號連結：[L66](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L66-L66)、[L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L94-L103)、[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L104-L104)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L109-L114)、[L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L116-L120)、[L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L131-L138)、[L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L166-L166)、[L176](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L176-L176)、[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L178-L178)、[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L187-L187)、[L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L193-L193)、[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L196-L196)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L201-L201)、[L205](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L205-L205)、[L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L213-L213)、[L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L218-L218)、[L224](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L224-L224)、[L232](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L232-L232)、[L236](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L236-L252)、[L255](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L255-L255)、[L258](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L258-L302)、[L340](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L340-L340)、[L344](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L344-L353)、[L358](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L358-L358)、[L373](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L373-L375)、[L396](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L396-L396)、[L397](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L397-L397)、[L398](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L398-L398)、[L399](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L399-L399)、[L400](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L400-L400)、[L401](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L401-L401)、[L402](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L402-L402)、[L422](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L422-L422)、[L443](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L443-L467)、[L470](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L470-L470)、[L471](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L471-L471)、[L472](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L472-L472)、[L473](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L473-L473)、[L477](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L477-L477)

</details>
