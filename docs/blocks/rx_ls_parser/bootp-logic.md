# `bootp`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`bootp`](bootp.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](bootp-logic.svg)](bootp-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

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

## 宣告

```systemverilog
L84   logic [271:0] axis_data;
L85   logic         axis_is_busy;
L86   logic         axis_vend_is_busy;
L87   logic         trigger;
L89   logic         ptp_sync_vld;
L309  logic                  axis_tuser;
L315  logic                  axis_vend_tuser;
L419  logic [495:0]        bootp_hdr;
L420  logic                bootp_hdr_valid;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv)）：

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

L399  assign o_axis_tuser[W_NUM_HOST-1:0]           = out_host_idx;

L400  assign o_axis_tuser[16+W_NUM_HOST:W_NUM_HOST] = 'd0;

L402  assign o_pld_len     = pld;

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

行號連結：[L66](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L66-L66)、[L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L94-L103)、[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L104-L104)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L109-L114)、[L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L116-L120)、[L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L131-L138)、[L255](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L255-L255)、[L258](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L258-L302)、[L399](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L399-L399)、[L400](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L400-L400)、[L402](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L402-L402)、[L443](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L443-L467)、[L470](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L470-L470)、[L471](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L471-L471)、[L472](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L472-L472)、[L473](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L473-L473)、[L477](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L477-L477)
