`rx_ls_parser` 匯集所有 host 埠的低速（LS）封包，分派給四個處理器，並把它們的回應統一加上 Ethernet / IPv4 / UDP header 送回對應的 host 埠。整條路徑是 8-bit 寬。

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`rx_parser/rx_ls_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv) | 643 | 輸入 / 輸出仲裁、UDP header 組裝 |
| [`ecb/ecb_rdwr_ctrl.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv) | 776 | ECB 暫存器讀寫協定 |
| [`ecb/ecb_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_pkg.sv) | 33 | 命令碼 |
| [`bootp/bootp.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv) | 481 | 裝置宣告（enumeration）與 IP 指派 |
| [`rx_parser/arp_ping_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv) | 279 | ARP、ICMP echo、UDP loopback |
| `ctrl_bus_evt_int` | | 中斷封包（只送不收），見 [event.md](@/rx_ls_parser/ctrl_bus_evt_int.md) |

實例：[`HOLOLINK_top.sv#L466`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L466)。### 內部結構

```mermaid
flowchart LR
  subgraph IN["每個 host 埠一條 8-bit LS"]
    H0["rx_parser[0].o_ls"]
    H1["rx_parser[1].o_ls"]
  end
  ARBI["u_inp_axis_arb<br/>Round-robin（依 host）"]
  DEMUX{"tuser[5:0]<br/>LS 旗標"}
  APP["arp_ping_pkt_proc"]
  ECB["ecb_rdwr_ctrl"]
  BOOT["bootp"]
  EVT["ctrl_bus_evt_int"]
  ARBO["u_out_axis_arb<br/>Round-robin（依來源）"]
  HDR["加 Eth/IPv4/UDP header<br/>IPv4 checksum"]
  OUT(["o_axis_*<br/>tvalid[NUM_HOST]"])
  APBM(["m_apb[0]"])
  H0 --> ARBI
  H1 --> ARBI --> DEMUX
  DEMUX -- "0 Loopback / 3 Ping / 4 ARP" --> APP
  DEMUX -- "2 ECB / 5 RoCE-ECB" --> ECB
  DEMUX -- "1 BOOTP" --> BOOT
  ECB --> APBM
  APP & ECB & BOOT & EVT --> ARBO --> HDR --> OUT
```

| RX index | 來源 | TX index | 來源 |
|---|---|---|---|
| 0 | Loopback | 0 | ECB 回應 |
| 1 | BOOTP | 1 | Event 中斷 |
| 2 | ECB | 2 | BOOTP |
| 3 | Ping | 3 | ARP / Ping / Loopback |
| 4 | ARP | | |
| 5 | RoCE-ECB | | |

### `rx_ls_parser`

| 步驟 | 行為 | 原始碼 |
|---|---|---|
| 輸入仲裁 | `axis_arb`（round-robin，依 host，有 skid）。輸出 `o_axis_idx` 記下來源 host，回應時用它選本機 MAC / IP 與輸出埠 | [rx_ls_parser.sv#L145–L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L145-L171) |
| 分派 | `tuser[5:0]` 是 `rx_parser` 產生的 one-hot 類別；只有對應處理器的 `tvalid` 拉高，`tready` 也只看那個處理器 | [rx_ls_parser.sv#L169–L171](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L169-L171) |
| 輸出仲裁 | 4 個來源（ECB、事件、BOOTP、ARP/Ping）round-robin | [rx_ls_parser.sv#L357–L381](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L357-L381) |
| Header | ARP / Ping / Loopback 自帶完整封包（`hdr_en = 0`）；其他來源只給 payload 與位址欄位，這裡組 42 byte header | [rx_ls_parser.sv#L407–L551](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L407-L551) |
| ICRC | RoCE-ECB 的回應經 `roce_icrc` 附加 ICRC | [rx_ls_parser.sv#L554–L583](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L554-L583) |
| 輸出緩衝 | `axis_buffer`：8 bit → HIF 寬度、深度 2 × MTU、`WAIT2SEND = 1`（store-and-forward） | [rx_ls_parser.sv#L596–L623](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L596-L623) |
| 輸出 | 資料線所有 host 共用，`tvalid` 只對目標 host 拉高，`tready` 也只取目標 host 的 | [rx_ls_parser.sv#L626–L635](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L626-L635) |

組出的 header：

| 層 | 欄位 |
|---|---|
| Ethernet | dest = 請求者 MAC、src = 本機 MAC（依來源 host）、type `0x0800` |
| IPv4 | version 4、IHL 5、DSCP / ECN 0、total length = payload + 28、ID 0、flags `010`（DF）、TTL 64、protocol 17 |
| UDP | src = 本機埠、dest = 請求者埠、length = payload + 8、checksum 0 |

IPv4 checksum 用 4 級管線算 `src IP + dst IP + 0xC52D + pld_len`（[rx_ls_parser.sv#L499–L514](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L499-L514)），常數與 `dp_pkt_top` 相同（見 [dp_pkt_top §7](@/dp_pkt_top/README.md#7-rocev2-header)）。每個封包開始時 `ipv4_chksum_state` 先數 4 拍，等 checksum 算好才放行輸出。

### 暫存器

| 區塊 | 基底 | 內容 |
|---|---|---|
| ECB | `0x0000_0300` | `ecb_addr_lsb`（0x04）、`ecb_addr_msb`（0x08）、`ecb_rkey`（0x0C）、`ecb_pkey`（0x10）、`ecb_dest_qp`（0x14）：RoCE-ECB 回應用 |
