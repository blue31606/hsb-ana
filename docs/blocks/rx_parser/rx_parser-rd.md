# `rx_parser`：讀出控制・分流

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › **讀出控制・分流**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形），hdr_ready → hdr_rden。回到模組頁：[`rx_parser`](README.md)。

## 概要

讀出控制：metadata FIFO 有資料（`hdr_ready`）時讀一筆（`hdr_rden`），依分類把資料 FIFO 的封包送往對應的出口（`rx_ls_parser`、PTP、`sensor_tx_pkt_proc`、bridge、`eth_pkt`）。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_roce_ack` | `ack_empty` |
| ← | `fcs_buffer` | `fcs_empty` |
| ← | `hdr_buffer` | `hdr_empty` |
| ← | `ipv4_buffer` | `ipv4_empty` |
| → | `u_roce_ack` | `ack_pkt_done`、`ack_pkt_is_err`、`hdr_rden` |
| → | `hdr_buffer` | `hdr_rden` |
| → | `ipv4_buffer` | `hdr_rden` |
| → | `fcs_buffer` | `hdr_rden` |
| → | `o_stx_axis_*（輸出埠）` | `o_stx_axis_tuser` |

### 原始碼

**宣告**

```systemverilog
L312  logic                                 ipv4_empty;
L313  logic                                 fcs_empty;
L314  logic                                 hdr_rden;
L319  logic                                 ack_pkt_done;
L320  logic                                 ack_pkt_is_err;
L473  logic hdr_empty;
L596  logic ack_empty;
```

**用到上面訊號的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)）

```systemverilog
L325  always_ff @(posedge host_clk) begin
L326    if (host_rst) begin
L327      ipv4_calc_stage1                    <= '{default:0};
L328      ipv4_calc_stage2                    <= '{default:0};
L329      ipv4_calc_stage3                    <= '{default:0};
L330      ipv4_calc_stage4                    <= '{default:0};
L331      parser_ipv4_chksum_err_cnt          <= '0;
L332      parser_ipv4_chksum_iserr            <= '0;
L333      is_ipv4_type                        <= '0;
L334      ack_pkt_done                        <= '0;
L335      ack_pkt_is_err                      <= '0;
L336    end
L337    else begin
L338      is_ipv4_type <= {is_ipv4_type[IPV4_STAGES-3:0],(eth_hdr_i.ethertype == 16'h0800)};
L339      ack_pkt_done   <= i_axis_rx_tvalid && i_axis_rx_tlast;
L340      ack_pkt_is_err <= fcs_err_data || buf_rls_afull;
L341      //If the packet is IPv4 and there is a IPv4 checksum failure, add to stat counter. Reset on sync'ed SW signal.
L342      if (inst_dec_stat_rst) begin
L343        parser_ipv4_chksum_err_cnt          <= '0;
L344      end
L345      else begin
L346        parser_ipv4_chksum_err_cnt          <= (parser_ipv4_chksum_err_cnt[32]) ? '1 : parser_ipv4_chksum_err_cnt + parser_ipv4_chksum_iserr;
L347      end
L348  
L349      if (hdr_valid) begin
L350        ipv4_calc_stage1[0]               <= {ip_hdr_i.ver_ihl, ip_hdr_i.dscp_ecn} + ip_hdr_i.length;
L351        ipv4_calc_stage1[1]               <= ip_hdr_i.id + ip_hdr_i.flags_frag;
L352        ipv4_calc_stage1[2]               <= {ip_hdr_i.ttl, ip_hdr_i.protocol} + ip_hdr_i.chksum;
L353        ipv4_calc_stage1[3]               <= ip_hdr_i.src_addr[31:16] + ip_hdr_i.src_addr[15:0];
L354        ipv4_calc_stage1[4]               <= ip_hdr_i.dest_addr[31:16] + ip_hdr_i.dest_addr[15:0];
L355      end
L356  
L357      if (proc_pipeline[0]) begin
L358        ipv4_calc_stage2[0]               <= ipv4_calc_stage1[0][15:0] + ipv4_calc_stage1[1][15:0];
L359        ipv4_calc_stage2[1]               <= ipv4_calc_stage1[2][15:0] + ipv4_calc_stage1[3][15:0];
L360        ipv4_calc_stage2[2]               <= ipv4_calc_stage1[4][15:0] + (ipv4_calc_stage1[0][16] + ipv4_calc_stage1[1][16] + ipv4_calc_stage1[2][16] + ipv4_calc_stage1[3][16] + ipv4_calc_stage1[4][16]);
L361      end
L362  
L363      if (proc_pipeline[1]) begin
L364        ipv4_calc_stage3[0]               <= ipv4_calc_stage2[0][15:0] + ipv4_calc_stage2[1][15:0];
L365        ipv4_calc_stage3[1]               <= ipv4_calc_stage2[2][15:0] + (ipv4_calc_stage2[0][16] + ipv4_calc_stage2[1][16] + ipv4_calc_stage2[2][16]);
L366      end
L367  
L368      if (proc_pipeline[2]) begin
L369        ipv4_calc_stage4[0]               <= (ipv4_calc_stage3[0][16] + ipv4_calc_stage3[1][16]) + ipv4_calc_stage3[0][15:0] + ipv4_calc_stage3[1][15:0];
L370      end
L371  
L372      if (proc_pipeline[3] && (is_ipv4_type[3])) begin
L373        parser_ipv4_chksum_iserr        <= !(&(ipv4_calc_stage4[0][15:0] + ipv4_calc_stage4[0][16]));
L374      end
L375      else begin
L376        parser_ipv4_chksum_iserr        <= '0;
L377      end
L378    end
L379  end

L651      assign ack_empty         = '0;

L712  always_ff @(posedge host_clk) begin
L713    if (host_rst) begin
L714      buf_axis_tready <= '0;
L715      hdr_ready       <= '0;
L716    end
L717    else begin
L718      hdr_ready <= (!ipv4_empty && !fcs_empty && !hdr_empty && !hdr_rden && !ack_empty);
L719      if (buf_axis_tready) begin
L720        buf_axis_tready <= !buf_axis_eop;
L721      end
L722      else begin
L723        buf_axis_tready <= (hdr_ready);
L724      end
L725    end
L726  end

L728  assign hdr_rden = (hdr_ready && !buf_axis_tready);

L846  assign o_stx_axis_tuser   = '0;
```

行號連結：[L325](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L325-L379)、[L651](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L651-L651)、[L712](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L712-L726)、[L728](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L728-L728)、[L846](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L846-L846)

</details>
