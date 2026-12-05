# `rx_ls_parser`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](rx_ls_parser-logic.svg)](rx_ls_parser-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `ecb_rdwr_ctrl_inst` | `host_ip_addr`、`pld_len` |
| ← | `u_bootp` | `host_ip_addr`、`pld_len` |
| ← | `u_evt_int` | `host_ip_addr`、`pld_len` |
| ← | `u_axis_buffer` | `wout_axis_thost_idx`、`wout_axis_tvalid` |
| → | `o_axis_*（輸出埠）` | `o_axis_tvalid` |

## 宣告

```systemverilog
L122  logic   [31:0]   host_ip_addr      [NUM_LS_TX_INST];
L125  logic   [15:0]   pld_len           [NUM_LS_TX_INST];
L590  logic                         wout_axis_tvalid;
L591  logic [W_NUM_HOST-1:0]        wout_axis_thost_idx ;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv)）：

```systemverilog
L208  assign host_ip_addr [ARP_PING_TX_IDX] = '0;

L211  assign pld_len      [ARP_PING_TX_IDX] = '0;

L398  assign hif_ip_addr       = host_ip_addr  [out_axis_idx];

L400  assign hdr_pld_len       = pld_len [out_axis_idx];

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
```

行號連結：[L208](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L208-L208)、[L211](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L211-L211)、[L398](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L398-L398)、[L400](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L400-L400)、[L626](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L626-L635)
