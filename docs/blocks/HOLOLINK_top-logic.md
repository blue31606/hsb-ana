# `HOLOLINK_top`：頂層 glue

位置：[`HOLOLINK_top`](README.md) › **頂層 glue**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：init_done 閘控・MAC 位址・pause 合併

頂層自己的 always / assign：`init_done` 閘控（初始化完成前擋住部分輸出）、裝置 MAC / IP 位址的組合，以及把各 SIF TX 的 pause 請求合併成每個 host 埠一個。

[![頂層 glue](HOLOLINK_top-logic.svg)](HOLOLINK_top-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_eeprom_info` | `eeprom_crc_err`、`eeprom_dval`、`eeprom_mac_addr` |
| ← | `其他（輸入埠）` | `endif`、`i_enum_vld`、`i_mac_addr` |
| ← | `u_glb_ctrl` | `hsb_ctrl` |
| ← | `u_ptp_top` | `ptp_frac_nano_sec`、`ptp_tx_axis_tvalid` |
| ← | `u_ptp_apb_cdc` | `ptp_nano_sec_sync_apb`、`ptp_sec_sync_apb`、`ptp_sync_apb_valid` |
| ← | `u_ptp_hif_cdc` | `ptp_sync_hif_valid` |
| ← | `u_tx_stream_buffer` | `tx_pause_req` |
| → | `rx_parser` | `dev_mac_addr` |
| → | `u_rx_ls_parser` | `dev_mac_addr` |
| → | `u_ptp_top` | `dev_mac_addr` |
| → | `u_dp_pkt_top` | `dev_mac_addr` |
| → | `u_pause_gen` | `dev_mac_addr`、`host_pause_req` |
| → | `其他（輸出埠）` | `i_ptp_sec`、`o_init_done` |
| → | `u_init_done_sync` | `init_done` |

## 宣告

```systemverilog
L279  logic [47               :0] dev_mac_addr                  [`HOST_IF_INST];
L343  logic        ptp_sync_hif_valid;
L344  logic [47:0] ptp_sec_sync_apb;
L345  logic [31:0] ptp_nano_sec_sync_apb;
L346  logic        ptp_sync_apb_valid;
L352  logic [47:0]              ptp_frac_nano_sec;
L534  logic         init_done;
L536  logic         eeprom_dval;
L672  logic [`HOST_IF_INST  -1:0] ptp_tx_axis_tvalid;
L773  logic [63:0] hsb_ctrl;
L810  logic [47 :0] eeprom_mac_addr;
L818  logic         eeprom_crc_err;
L1653     logic [`HOST_IF_INST-1     :0] tx_pause_req            [`SENSOR_TX_IF_INST];
L1654     logic [`HOST_IF_INST-1     :0] host_pause_req;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv)）：

```systemverilog
L565  always_ff @(posedge i_apb_clk) begin
L566    if (o_apb_rst) begin
L567      init_done     <= 1'b0;
L568      eeprom_dval_r <= 1'b0;
L569    end
L570    else begin
L571      if (eeprom_dval) begin
L572        eeprom_dval_r <= eeprom_dval;
L573      end
L574  
L575      if (eeprom_dval_r && sys_init_done) begin
L576        init_done <= 1'b1;
L577      end
L578    end
L579  end

L581  assign o_init_done = init_done;

L683    always_comb begin
L684      ptp_tx_axis_tvalid_gated = '0;
L685      ptp_tx_axis_tvalid_gated[0] = ptp_tx_axis_tvalid;
L686    end

L736        assign ptp_tx_axis_tvalid[i] = '0;

L745    assign ptp_tx_axis_tvalid = '{default:0};

L752    assign ptp_sec            = i_ptp_sec;

L754    assign ptp_frac_nano_sec  = 0;

L757    always_ff @(posedge i_ptp_clk) begin
L758      if (o_ptp_rst) begin
L759        sec_r <= 1'b0;
L760        pps   <= 1'b0;
L761      end
L762      else begin
L763        sec_r <= i_ptp_sec[0];
L764        pps   <= (sec_r != i_ptp_sec[0]) ? 1'b1 : 1'b0;
L765      end
L766    end

L800  assign o_sw_sen_rst = ~hsb_ctrl[63:32];

L801  assign o_sw_sys_rst =  hsb_ctrl[3];

L846        always_ff @(posedge i_apb_clk) begin
L847          dev_mac_addr[i]  <= eeprom_mac_addr + i;
L848        end

L854    assign eeprom_dval      = i_enum_vld;

L855    assign eeprom_mac_addr  = 0;

L865        always_ff @(posedge i_apb_clk) begin
L866          dev_mac_addr[i]  <= i_mac_addr[i];
L867        end

L1729     always_comb begin
L1730       host_pause_req        = '0;
L1731       for (int i = 0; i < `HOST_IF_INST; i++) begin
L1732         for (int j = 0; j < `SENSOR_TX_IF_INST; j++) begin
L1733           host_pause_req[i] = host_pause_req[i] | tx_pause_req[j][i];
L1734         end
L1735       end
L1736     end
```

行號連結：[L565](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L565-L579)、[L581](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L581-L581)、[L683](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L683-L686)、[L736](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L736-L736)、[L745](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L745-L745)、[L752](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L752-L752)、[L754](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L754-L754)、[L757](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L757-L766)、[L800](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L800-L800)、[L801](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L801-L801)、[L846](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L846-L848)、[L854](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L854-L854)、[L855](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L855-L855)、[L865](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L865-L867)、[L1729](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1729-L1736)
