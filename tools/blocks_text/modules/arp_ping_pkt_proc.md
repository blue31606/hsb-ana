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
