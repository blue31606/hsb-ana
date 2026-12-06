# `routing_table`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`routing_table`](README.md)。

## 概要

bridge 模式的 MAC 學習與查詢表。學習：每個 sensor 輸入收到封包 header（`hdr_valid` 上升）時取出來源 MAC（`hdr_data[95:48]`）放進 `mac_data`，`mac_valid` 等待 `u_rrarb_sensor` 授權；CAM 空閒時（沒有查詢請求）把「來源 MAC → 這個輸入的 one-hot」寫進 `routing_cam`。查詢：host 端送來 `i_mac_req` 時（查詢優先於學習），用 `u_rrarb_host` 選一個 host 埠，以它的目的 MAC 查 CAM；兩拍後得到結果 `o_dest_port`：廣播 MAC 或 PTP 多播位址送所有埠、全 0 MAC 丟棄、其餘用 CAM 查到的埠。另外偵測 PTP：目的位址是可轉發的 PTP 多播時拉 `o_chk_del_req`，Ethernet type 是 PTP 且訊息型別是 Delay_Req 時拉 `o_is_del_req`，給 bridge 計算駐留時間。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `routing_cam` | `cam_data_val`、`cam_rd_data` |
| ← | `u_rrarb_host` | `dest_val` |
| ← | `axis_to_destmac` | `hdr_data`、`hdr_valid` |
| ← | `其他（輸入埠）` | `i_mac_addr` |
| ← | `u_rrarb_sensor` | `mac_grant`、`wr_idx` |
| → | `routing_cam` | `cam_del`、`r_cam_key`、`r_cam_wr`、`r_cam_wr_data` |
| → | `u_rrarb_sensor` | `mac_valid`、`rrarb_idle` |
| → | `其他（輸出埠）` | `o_chk_del_req`、`o_dest_port`、`o_dest_val`、`o_is_del_req` |
| → | `u_rrarb_host` | `rrarb_idle` |

### 原始碼

**宣告**

```systemverilog
L55   logic  [N_INPT-1:0]      axis_handshake;
L56   logic  [N_INPT-1:0]      hdr_valid, hdr_valid_r;
L57   logic  [127:0]           hdr_data [N_INPT];
L58   logic  [N_INPT-1:0]      mac_valid;
L59   logic  [N_INPT-1:0]      mac_grant;
L60   logic  [47:0]            mac_data  [N_INPT];
L116  logic              cam_wr;
L117  logic              cam_del;
L118  logic [N_INPT-1:0] cam_wr_data;
L119  logic [47:0]       cam_key;
L120  logic [N_INPT-1:0] cam_rd_data;
L121  logic              cam_data_val;
L122  logic [N_HOST-1:0] dest_val;
L124  logic              r_cam_wr;
L125  logic [N_INPT-1:0] r_cam_wr_data;
L126  logic [47:0]       r_cam_key;
L127  logic [47:0]       rr_cam_key;
L128  logic [N_HOST-1:0] r_dest_val;
L129  logic [N_HOST-1:0] rr_dest_val;
L131  logic [W_INPT_IDX-1:0] wr_idx;
L132  logic [W_HOST_IDX-1:0] rd_idx;
L134  logic              rrarb_idle;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv)）

```systemverilog
L66     assign axis_handshake[i] = i_axis_tvalid[i] && i_axis_tready[i];

L85       always_ff @(posedge i_clk) begin
L86         if (i_rst) begin
L87           mac_data[i]      <= '0;
L88           mac_valid[i]     <= '0;
L89           hdr_valid_r[i]   <= '0;
L90           o_chk_del_req[i] <= '0;
L91           o_is_del_req [i] <= '0;
L92         end
L93         else begin
L94           mac_data [i]   <= ({hdr_valid_r[i],hdr_valid[i]}==2'b01) ? hdr_data[i][95:48] : mac_data[i];
L95           mac_valid[i]   <= (mac_grant[i])                         ? 1'b0 :
L96                             ({hdr_valid_r[i],hdr_valid[i]}==2'b01) ? 1'b1 :
L97                                                                    mac_valid[i];
L98           hdr_valid_r[i] <= hdr_valid[i];
L99   
L100          o_chk_del_req[i] <= ({hdr_valid_r[i],hdr_valid[i]}==2'b01) && (hdr_data[i][47:0]  == BE_PTP_FW_MULTI_ADDR);
L101          o_is_del_req[i]  <=  ((hdr_data[i][(12*8)+:16]  == BE_PTP_ETH_TYPE) &&      // Eth Type
L102                                (hdr_data[i][(14*8)+:4]   == MSG_DELAY_REQ))  ; // PTP Type
L103        end
L104    end

L158  assign rrarb_idle = '1;

L163  always_comb begin
L164    rd_idx = '0;
L165    for (int i = 0; i < N_HOST; i++) begin
L166      if (dest_val[i]) begin
L167        rd_idx = i;
L168      end
L169    end
L170  end

L193  always_comb begin
L194    cam_wr = '0;
L195    cam_del = '0;
L196    if (|i_mac_req) begin // Read priority
L197      cam_wr = '0;
L198    end
L199    else if (|mac_valid) begin
L200      cam_wr = '1;
L201    end
L202  end

L204  always_ff @(posedge i_clk) begin
L205    if (i_rst) begin
L206      r_cam_wr      <= '0;
L207      r_cam_key     <= '0;
L208      rr_cam_key    <= '0;
L209      r_cam_wr_data <= '0;
L210      r_dest_val    <= '0;
L211      rr_dest_val   <= '0;
L212    end
L213    else begin
L214      r_cam_wr      <= cam_wr;
L215      r_cam_key     <= cam_key;
L216      rr_cam_key    <= r_cam_key;
L217      r_cam_wr_data <= cam_wr_data;
L218      r_dest_val    <= dest_val;
L219      rr_dest_val   <= r_dest_val;
L220    end
L221  end

L224  assign cam_key     = (cam_wr) ? mac_data[wr_idx] : i_mac_addr[rd_idx];

L225  assign cam_wr_data = (cam_wr) ? mac_grant        : '0                ;

L227  always_ff @(posedge i_clk) begin
L228    if (i_rst) begin
L229      o_dest_port <= '0;
L230      o_dest_val  <= '0;
L231    end
L232    else begin
L233      o_dest_port <= ((rr_cam_key == '1) || (rr_cam_key == BE_PTP_FW_MULTI_ADDR) || (rr_cam_key == BE_PTP_NON_FW_MULTI_ADDR)) ? '1             : // Broadcast MAC
L234                      (rr_cam_key == '0)                                                                                      ? '0             : // Drop Packet
L235                                                                                                                               {'0,cam_rd_data}; // Read CAM
L236      o_dest_val  <= rr_dest_val;
L237    end
L238  end
```

行號連結：[L66](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L66-L66)、[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L85-L104)、[L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L158-L158)、[L163](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L163-L170)、[L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L193-L202)、[L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L204-L221)、[L224](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L224-L224)、[L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L225-L225)、[L227](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L227-L238)

</details>
