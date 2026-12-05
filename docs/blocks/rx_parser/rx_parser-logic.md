# `rx_parser`：暫存器・統計

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › **暫存器・統計**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

只接狀態暫存器：`stat_reg` 的 `inst_dec_stat` 固定為 0，`ipv4_chksum_err_cnt` 接到 IPv4 checksum 錯誤計數器 `parser_ipv4_chksum_err_cnt` 的低 32 bit，軟體可經 `u_reg_map` 讀到。rx_parser 主要的解析與分流邏輯在另外兩個六角形（欄位抽取・分類・IPv4 checksum，以及讀出控制・分流）。

[![暫存器・統計](rx_parser-logic.svg)](rx_parser-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `u_reg_map` | `stat_reg` |

## 宣告

```systemverilog
L153  logic [31:0]                          stat_reg [inst_dec_nstat];
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)）：

```systemverilog
L191  assign stat_reg[inst_dec_stat-stat_ofst]        = '{default:0};

L192  assign stat_reg[ipv4_chksum_err_cnt-stat_ofst]  = parser_ipv4_chksum_err_cnt[31:0];
```

行號連結：[L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L191-L191)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L192-L192)
