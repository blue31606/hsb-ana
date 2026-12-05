# `arp_ping_pkt_proc`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **`arp_ping_pkt_proc`**（`u_arp_ping_pkt_proc`）

原始碼：[`fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv)（280 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![arp_ping_pkt_proc block view](arp_ping_pkt_proc.svg)](arp_ping_pkt_proc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](arp_ping_pkt_proc-logic.md) | 把裝置 MAC 位址 `i_dev_mac_addr` 逐 host 埠打一拍成 `dev_mac_addr`… |

## 說明

### `arp_ping_pkt_proc`

`rx_parser` 先過濾（[rx_parser.sv#L558–L565](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L558-L565)）：

| 類別 | 條件 |
|---|---|
| ARP | EtherType `0x0806`、dest MAC 為本機或廣播、**target IP = 本機 IP** |
| Ping | IPv4、protocol 1、ICMP type 8、dest IP 與 dest MAC 都是本機 |
| Loopback | UDP、dest 埠 4096、dest IP 與 dest MAC 都是本機 |

`arp_ping_pkt_proc` 把前 42 byte header 攤平，逐 byte 重排後換掉原封包的 header，payload 原樣送回（[arp_ping_pkt_proc.sv#L148–L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L148-L191)）：

| 封包 | header 改寫 |
|---|---|
| ARP | Ethernet dest = 請求者 MAC、src = 本機 MAC；opcode 改 2；sender = 本機 MAC + 請求中的 target IP；target = 請求者的 sender MAC / IP |
| Ping | MAC、IP 對調；ICMP type 改 0；checksum 增量更新 `+0x0800`（one's complement，含進位折回，[arp_ping_pkt_proc.sv#L193–L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L193-L196)）；IPv4 checksum 不變（只對調位址） |
| Loopback | MAC、IP、UDP 埠對調，其餘不變 |

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `8` |  |
| `KEEP_WIDTH` | `(AXI_DWIDTH / 8)` |  |
| `W_USER` | `17` |  |
| `NUM_HOST` | `1` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_ls_parser`](README.md) | [`u_arp_ping_pkt_proc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L183) | `AXI_DWIDTH = AXI_LS_DWIDTH`、`W_USER = W_NUM_HOST+AXI_UWIDTH`、`NUM_HOST = NUM_HOST` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_axis_in_reg` | [`axis_reg`](../lib/axis_reg.md) |  | [L72](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L72-L74) |
| `axis_to_ciaddr` | [`axis_to_vec`](../lib/axis_to_vec.md) |  | [L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L111-L114) |
| `hdr_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) |  | [L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L210-L214) |
| `u_axis_reg` | [`axis_reg`](../lib/axis_reg.md) |  | [L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L264-L266) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_to_ciaddr` | `hdr_to_axis` | hdr_out_array、hdr_valid | `hdr_out_array`、`hdr_valid` |
| `hdr_to_axis` | `u_axis_reg` | w_axis_* | `w_axis_tdata`、`w_axis_tkeep`、`w_axis_tlast`、`w_axis_tvalid` |
| `hdr_to_axis` | `axis_to_ciaddr` | hdr_done | `hdr_done` |
| `hdr_to_axis` | `本層邏輯` | hdr_axis_* | `hdr_axis_tuser` |
| `i_arp_axis_*（輸入）` | `u_axis_in_reg` | i_arp_axis_*、inp_* | `i_arp_axis_tvalid`、`inp_tvalid` |
| `i_axis_*（輸入）` | `u_axis_in_reg` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser` |
| `其他（輸入）` | `本層邏輯` | i_dev_mac_addr | `i_dev_mac_addr` |
| `i_lpb_axis_*（輸入）` | `u_axis_in_reg` | i_lpb_axis_*、inp_* | `i_lpb_axis_tvalid`、`inp_tvalid` |
| `i_ping_axis_*（輸入）` | `u_axis_in_reg` | i_ping_axis_*、inp_* | `i_ping_axis_tvalid`、`inp_tvalid` |
| `u_axis_in_reg` | `本層邏輯` | in_arp_axis_* | `in_arp_axis_tvalid` |
| `u_axis_in_reg` | `axis_to_ciaddr` | in_axis_*<br/>＋hdr_done | `hdr_done`、`in_axis_tdata`、`in_axis_tkeep`、`in_axis_tlast`、`in_axis_tvalid` |
| `u_axis_in_reg` | `u_axis_reg` | w_axis_* | `w_axis_tdata`、`w_axis_tkeep`、`w_axis_tlast`、`w_axis_tuser`、`w_axis_tvalid` |
| `u_axis_in_reg` | `hdr_to_axis` | hdr_out_array | `hdr_out_array` |
| `u_axis_reg` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_axis_reg` | `axis_to_ciaddr` | hdr_done | `hdr_done` |

</details>

## 埠

<details><summary>17 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_arp_axis_tvalid` | 輸入 | 1 |
| `i_ping_axis_tvalid` | 輸入 | 1 |
| `i_lpb_axis_tvalid` | 輸入 | 1 |
| `i_axis_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_tlast` | 輸入 | 1 |
| `i_axis_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_tkeep` | 輸入 | `[KEEP_WIDTH-1:0]` |
| `o_axis_tready` | 輸出 | 1 |
| `i_dev_mac_addr` | 輸入 | `[47:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `i_axis_tready` | 輸入 | 1 |

</details>

## 被誰使用

- [`rx_ls_parser`](README.md)：`u_arp_ping_pkt_proc`
