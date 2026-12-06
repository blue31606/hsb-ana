# `arp_ping_pkt_proc`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **`arp_ping_pkt_proc`**（`u_arp_ping_pkt_proc`）

## 功能綜觀

回應 ARP 請求與 ICMP echo（ping），位於 `rx_ls_parser` 內。收到目的位址為本機的請求時，改寫 header（交換來源 / 目的位址、改 opcode / type）後把封包原路送回，來源 MAC 為本機 MAC。

原始碼：[`fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv)（280 行）。分類：封包資料路徑。

## 方塊圖

[![arp_ping_pkt_proc block view](arp_ping_pkt_proc.svg)](arp_ping_pkt_proc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_in_reg` | [`axis_reg`](../lib/axis_reg.md) | 輸入暫存級，把 ARP、ping、loopback 等輸入合併成一條並打一拍。 |
| `axis_to_ciaddr` | [`axis_to_vec`](../lib/axis_to_vec.md) | 收集輸入封包的 header 成向量，供產生回應 header（交換來源 / 目的位址）。 |
| `hdr_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) | 把改寫後的回應 header 轉回 AXIS 拍。 |
| `u_axis_reg` | [`axis_reg`](../lib/axis_reg.md) | 輸出暫存級：回應 header 之後接原封包的其餘內容，輸出到 `o_axis_*`。 |
| 本層邏輯「本層邏輯」 | — | 把裝置 MAC 位址 `i_dev_mac_addr` 逐 host 埠打一拍成 `dev_mac_addr`… |

### `u_axis_in_reg`（axis_reg）

輸入暫存級，把 ARP、ping、loopback 等輸入合併成一條並打一拍。

- 輸入來自：埠 `i_arp_axis_*`（i_arp_axis_*、inp_*）；埠 `i_axis_*`（i_axis_*）；埠 `i_lpb_axis_*`（i_lpb_axis_*、inp_*）；埠 `i_ping_axis_*`（i_ping_axis_*、inp_*）
- 輸出送往：本層邏輯「本層邏輯」（in_arp_axis_*）；`axis_to_ciaddr`（in_axis_*、＋hdr_done）；`u_axis_reg`（w_axis_*）；`hdr_to_axis`（hdr_out_array）
- 參數：`DWIDTH = AXI_DWIDTH + (AXI_DWIDTH/8) + W_USER + 1 + 3`
- 原始碼：[L72](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L72-L74)

### `axis_to_ciaddr`（axis_to_vec）

收集輸入封包的 header 成向量，供產生回應 header（交換來源 / 目的位址）。

- 輸入來自：`hdr_to_axis`（hdr_done）；`u_axis_in_reg`（in_axis_*、＋hdr_done）；`u_axis_reg`（hdr_done）
- 輸出送往：`hdr_to_axis`（hdr_out_array、hdr_valid）
- 參數：`DATA_WIDTH = HDR_BYTES*8`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L111-L114)

### `hdr_to_axis`（vec_to_axis）

把改寫後的回應 header 轉回 AXIS 拍。

- 輸入來自：`axis_to_ciaddr`（hdr_out_array、hdr_valid）；`u_axis_in_reg`（hdr_out_array）
- 輸出送往：`u_axis_reg`（w_axis_*）；`axis_to_ciaddr`（hdr_done）；本層邏輯「本層邏輯」（hdr_axis_*）
- 參數：`DATA_WIDTH = HDR_BYTES*8`、`REG_DATA = 0`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L210-L214)

### `u_axis_reg`（axis_reg）

輸出暫存級：回應 header 之後接原封包的其餘內容，輸出到 `o_axis_*`。

- 輸入來自：`hdr_to_axis`（w_axis_*）；`u_axis_in_reg`（w_axis_*）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；`axis_to_ciaddr`（hdr_done）
- 參數：`DWIDTH = AXI_DWIDTH + (AXI_DWIDTH/8) + W_USER + 1`
- 原始碼：[L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L264-L266)

### 本層邏輯「本層邏輯」

把裝置 MAC 位址 `i_dev_mac_addr` 逐 host 埠打一拍成 `dev_mac_addr`，給 ARP / ICMP 回覆封包的 header 使用（回覆封包的來源 MAC 就是本裝置的 MAC）。其餘的封包判斷與回覆邏輯在本模組的子模組中。

- 輸入來自：`hdr_to_axis`（hdr_axis_*）；本模組的輸入埠（i_dev_mac_addr）；`u_axis_in_reg`（in_arp_axis_*）
- 詳細說明：[本層邏輯](arp_ping_pkt_proc-logic.md)

## 運作細節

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

## 參考

<details markdown="1"><summary>參數（4）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `8` |  |
| `KEEP_WIDTH` | `(AXI_DWIDTH / 8)` |  |
| `W_USER` | `17` |  |
| `NUM_HOST` | `1` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_ls_parser`](README.md) | [`u_arp_ping_pkt_proc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L183) | `AXI_DWIDTH = AXI_LS_DWIDTH`、`W_USER = W_NUM_HOST+AXI_UWIDTH`、`NUM_HOST = NUM_HOST` |

</details>

<details markdown="1"><summary>連線明細（15）</summary>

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

<details markdown="1"><summary>埠（17）</summary>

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

被誰使用：[`rx_ls_parser`](README.md)（`u_arp_ping_pkt_proc`）
