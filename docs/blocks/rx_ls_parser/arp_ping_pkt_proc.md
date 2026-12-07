# `arp_ping_pkt_proc`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **`arp_ping_pkt_proc`**（`u_arp_ping_pkt_proc`）

## 功能綜觀

回應 ARP 請求與 ICMP echo（ping），位於 `rx_ls_parser` 內。收到目的位址為本機的請求時，改寫 header（交換來源 / 目的位址、改 opcode / type）後把封包原路送回，來源 MAC 為本機 MAC。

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
| 本層邏輯：本層邏輯 | — | 把裝置 MAC 位址 `i_dev_mac_addr` 逐 host 埠打一拍成 `dev_mac_addr`… |

### `u_axis_in_reg`（axis_reg）

輸入暫存級，把 ARP、ping、loopback 等輸入合併成一條並打一拍。

### `axis_to_ciaddr`（axis_to_vec）

收集輸入封包的 header 成向量，供產生回應 header（交換來源 / 目的位址）。

### `hdr_to_axis`（vec_to_axis）

把改寫後的回應 header 轉回 AXIS 拍。

### `u_axis_reg`（axis_reg）

輸出暫存級：回應 header 之後接原封包的其餘內容，輸出到 `o_axis_*`。

### 本層邏輯：本層邏輯

把裝置 MAC 位址 `i_dev_mac_addr` 逐 host 埠打一拍成 `dev_mac_addr`，給 ARP / ICMP 回覆封包的 header 使用（回覆封包的來源 MAC 就是本裝置的 MAC）。其餘的封包判斷與回覆邏輯在本模組的子模組中。

## 運作機制

`rx_parser` 先過濾：

| 類別 | 條件 |
|---|---|
| ARP | EtherType `0x0806`、dest MAC 為本機或廣播、**target IP = 本機 IP** |
| Ping | IPv4、protocol 1、ICMP type 8、dest IP 與 dest MAC 都是本機 |
| Loopback | UDP、dest 埠 4096、dest IP 與 dest MAC 都是本機 |

`arp_ping_pkt_proc` 把前 42 byte header 攤平，逐 byte 重排後換掉原封包的 header，payload 原樣送回：

| 封包 | header 改寫 |
|---|---|
| ARP | Ethernet dest = 請求者 MAC、src = 本機 MAC；opcode 改 2；sender = 本機 MAC + 請求中的 target IP；target = 請求者的 sender MAC / IP |
| Ping | MAC、IP 對調；ICMP type 改 0；checksum 增量更新 `+0x0800`（one's complement，含進位折回）；IPv4 checksum 不變（只對調位址） |
| Loopback | MAC、IP、UDP 埠對調，其餘不變 |

## 相關

被誰使用：[`rx_ls_parser`](README.md)（`u_arp_ping_pkt_proc`）
