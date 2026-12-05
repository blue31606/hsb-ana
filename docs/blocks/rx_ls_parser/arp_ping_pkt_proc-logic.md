# `arp_ping_pkt_proc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`arp_ping_pkt_proc`](arp_ping_pkt_proc.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](arp_ping_pkt_proc-logic.svg)](arp_ping_pkt_proc-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `hdr_to_axis` | `hdr_axis_tuser` |
| ← | `其他（輸入埠）` | `i_dev_mac_addr` |
| ← | `u_axis_in_reg` | `in_arp_axis_tvalid` |

## 宣告

```systemverilog
L66   logic                    in_arp_axis_tvalid;
L207  logic                  hdr_axis_tuser;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv)）：

```systemverilog
L87   always_ff @(posedge i_pclk) begin
L88     for (int k=0; k<NUM_HOST; k++) begin
L89       dev_mac_addr[k]  <= i_dev_mac_addr[k];
L90     end
L91   end
```

行號連結：[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L87-L91)
