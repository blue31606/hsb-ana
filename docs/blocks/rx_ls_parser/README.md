# `rx_ls_parser`

位置：[`HOLOLINK_top`](../README.md) › **`rx_ls_parser`**（`u_rx_ls_parser`）

原始碼：[`fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv)（644 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![rx_ls_parser block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](rx_ls_parser-logic.md) | 低速（控制面）回覆封包共用一條輸出路徑，這裡做三件事。 |

## 說明

`rx_ls_parser` 匯集所有 host 埠的低速（LS）封包，分派給四個處理器，並把它們的回應統一加上 Ethernet / IPv4 / UDP header 送回對應的 host 埠。整條路徑是 8-bit 寬。

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`rx_parser/rx_ls_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv) | 643 | 輸入 / 輸出仲裁、UDP header 組裝 |
| [`ecb/ecb_rdwr_ctrl.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv) | 776 | ECB 暫存器讀寫協定 |
| [`ecb/ecb_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_pkg.sv) | 33 | 命令碼 |
| [`bootp/bootp.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv) | 481 | 裝置宣告（enumeration）與 IP 指派 |
| [`rx_parser/arp_ping_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv) | 279 | ARP、ICMP echo、UDP loopback |
| `ctrl_bus_evt_int` | | 中斷封包（只送不收），見 [event.md](../rx_ls_parser/ctrl_bus_evt_int.md) |

實例：[`HOLOLINK_top.sv#L466`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L466)。分析深度：四個檔案逐行。

### 內部結構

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

IPv4 checksum 用 4 級管線算 `src IP + dst IP + 0xC52D + pld_len`（[rx_ls_parser.sv#L499–L514](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L499-L514)），常數與 `dp_pkt_top` 相同（見 [dp_pkt_top §7](../dp_pkt_top/README.md#7-rocev2-header)）。每個封包開始時 `ipv4_chksum_state` 先數 4 拍，等 checksum 算好才放行輸出。

### 暫存器

| 區塊 | 基底 | 內容 |
|---|---|---|
| ECB | `0x0000_0300` | `ecb_addr_lsb`（0x04）、`ecb_addr_msb`（0x08）、`ecb_rkey`（0x0C）、`ecb_pkey`（0x10）、`ecb_dest_qp`（0x14）：RoCE-ECB 回應用 |

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `AXI_UWIDTH` | `17` |  |
| `AXI_LS_DWIDTH` | `8` |  |
| `ENUM_DWIDTH` | `296` |  |
| `NUM_LS_RX_INST` | `4` |  |
| `NUM_LS_TX_INST` | `4` |  |
| `NUM_HOST` | `1` |  |
| `UUID` | `128'h0000_0000_0000_0000_0060_0DCA_FEC0_FFEE` |  |
| `MTU` | `1500` | Maximum packet size in bytes |
| `SYNC_CLK` | `0` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_rx_ls_parser`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L477) | `AXI_DWIDTH = `HOST_WIDTH`、`AXI_UWIDTH = VLAN_TUSER`、`AXI_LS_DWIDTH = 8`、`ENUM_DWIDTH = ENUM_DWIDTH`、`MTU = `HOST_MTU`、`NUM_LS_RX_INST = NUM_LS_RX_INST`、`NUM_LS_TX_INST = NUM_LS_TX_INST`、`NUM_HOST = `HOST_IF_INST`、`UUID = `UUID`、`SYNC_CLK = SYNC_CLK_HIF_APB` |

## 注意事項

1. `regmap_pkg.sv` 的 `ecb_addr_lsb` / `ecb_addr_msb` 註解位址寫反（[all-registers.md](../system/registers.md#註解與程式不一致的項目)）。（[NT-2](../system/issues.md)）
2. `bootp` 的 IP 變數名為 `ciaddr`：它是送出 BOOTP request 時填在 ciaddr 欄位的「目前 IP」，收到 reply 時從 `yiaddr` 更新。命名與用途一致，不是錯誤。
3. LS 路徑吞吐量 = 1 byte / HIF 時脈。
4. ECB 寫入命令預設沒有回應，host 需要確認寫入時必須設 `ACK_REQUEST`。（[CP-2](../system/issues.md)）
5. 封包在 pair 中途結束時仍會執行一次不完整的 APB 存取。具體情境（R + X，未模擬）：enumeration 預設 `block_enable = 1`（`enumerator.cpp`），此時 host 的 `write_uint32(address, value)` 也包成單組 `WriteData`，一律用 `WR_BLOCK`（[hololink.cpp#L562–L580](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/src/hololink/core/hololink.cpp#L562-L580)），所以**每一次單一暫存器寫入**都會觸發；只帶 1 組時 UDP payload 14 byte，frame 56 byte，被 MAC 補到 60 byte。多出的 4 byte 0 會被當成第二組的 addr，`tlast` 隨即到來，FSM 以 `addr = 0x0000_0000`、`data = 上一組的資料`（`cmd_dout` 只在 IDLE / FLUSH 清除）執行一次寫入，也就是寫到 `glb_scratch`；回應也會多一組 pair。前提是板級 MAC 不移除補齊 byte，且封包沒有 VLAN。（[CP-1](../system/issues.md)）
6. 任何送到 UDP 12268、dest MAC 為本機的 BOOTP reply 都會改變 HSB 的 IP，沒有 xid / chaddr 驗證。（[CP-4](../system/issues.md)）
7. `cmd_dout` 跨時脈沒有同步器，依賴「資料先固定、控制後同步」的時序；需要合成約束。（[CP-3](../system/issues.md)）
8. `rx_ls_parser` 是所有 host 埠共用的單一路徑：一個長的 `WR_BLOCK` 在執行期間（每組都要 APB 往返）會擋住其他 host 埠的 ARP、BOOTP、Ping；輸出緩衝也是共用的，某個 host 埠的 `eth_pkt` 不收時會擋住其他埠的回應（R：輸入 `u_inp_axis_arb` 以封包為單位 round-robin，各引擎與輸出仲裁 `u_out_axis_arb` 都只有一份）。（[CP-5](../system/issues.md)）

### CP-1

**低**｜封包在 pair 中途結束仍執行一次 APB 存取；只帶 1 組的 `WR_BLOCK`（14 byte payload，frame 56 byte）被補到 60 byte 時，多出的 4 byte 0 會觸發一次寫往位址 0（`glb_scratch`）的額外存取

- 觸發條件：**host 預設設定下每一次單一暫存器寫入**：enumeration 預設 `block_enable = 1`，`write_uint32(address, value)` 一律走單組 `WR_BLOCK`
- 確認方法：R + X
- 建議修正：見 F-7（見下方）
- 定向測試 S1 `dt_ecb_single_pair_block`（系統）：激勵：先寫 `glb_scratch` 標記值，再送只帶 1 組（寫 `ptp_scratch`）的 `WR_BLOCK`，frame 補到 60 byte；判斷：`ptp_scratch` 被寫入，`glb_scratch` 不變；在 `41cecaa` 上預期：`glb_scratch` 被覆寫，失敗

#### 修正草稿 F-7：ECB 不完整的 pair

兩種改法擇一：

1. 和 RoCE-ECB 一樣用 UDP length 算 pair 數：`total_pairs = (udp_len − 8 − ECB_HDR_BYTES) >> 3`，到數後忽略剩下的 byte（包括 MAC 補齊的 0）。
2. `DCD_DATA` 在一組 pair 收滿 8 byte 前看到 `tlast` 時，不發 APB 存取，直接結束。

第 1 種同時解決「補齊 byte 被當成 pair」與「pair 中途結束」兩個問題。

### CP-2

**低**｜寫入命令沒有 `ACK_REQUEST` 時不回應

- 觸發條件：第三方 host 軟體不設該旗標
- 確認方法：R + X
- 建議修正：文件化；host 端一律設定（目前已是）

### CP-3

**低**｜`cmd_dout` 跨時脈沒有同步器

- 觸發條件：合成約束不完整
- 確認方法：R
- 建議修正：加 `set_max_delay -datapath_only` 或改用 `reg_cdc`

### CP-5

**低**｜所有 host 埠共用一個 `rx_ls_parser`：輸入以封包為單位 round-robin（`u_inp_axis_arb`），ECB / ARP / BOOTP 引擎與輸出仲裁（`u_out_axis_arb`）都只有一份，一個埠的長 `WR_BLOCK` 會擋住其他埠的 ARP / Ping

- 觸發條件：多 host 埠同時使用
- 確認方法：R
- 建議修正：每埠一個輸出緩衝，或把 ECB 與 ARP / ICMP 分開

### NT-2

**註**｜`ecb_addr_lsb` / `ecb_addr_msb` 註解寫反

- 模組：`regmap_pkg`

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_inp_axis_arb` | [`axis_arb`](../lib/axis_arb.md) |  | [L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L145-L151) |
| `u_arp_ping_pkt_proc` | [`arp_ping_pkt_proc`](arp_ping_pkt_proc.md) |  | [L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L178-L183) |
| `ecb_rdwr_ctrl_inst` | [`ecb_rdwr_ctrl`](ecb_rdwr_ctrl.md) |  | [L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L219-L224) |
| `u_bootp` | [`bootp`](bootp.md) |  | [L263](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L263-L269) |
| `u_evt_int` | [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) |  | [L309](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L309-L314) |
| `u_out_axis_arb` | [`axis_arb`](../lib/axis_arb.md) |  | [L357](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L357-L363) |
| `u_axis_hdr` | [`axis_hdr`](../lib/axis_hdr.md) |  | [L528](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L528-L532) |
| `u_roce_icrc` | [`roce_icrc`](../lib/roce_icrc.md) |  | [L564](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L564-L567) |
| `u_axis_buffer` | [`axis_buffer`](../lib/axis_buffer.md) |  | [L596](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L596-L602) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_roce_icrc` | `u_axis_buffer` | crc_axis_* | `crc_axis_tdata`、`crc_axis_tkeep`、`crc_axis_tlast`、`crc_axis_tuser`、`crc_axis_tvalid` |
| `ecb_rdwr_ctrl_inst` | `u_axis_hdr` | hdr_crc_*<br/>＋header_be | `hdr_crc`、`header_be` |
| `u_bootp` | `u_axis_hdr` | header_be | `header_be` |
| `u_evt_int` | `u_axis_hdr` | header_be | `header_be` |
| `u_axis_hdr` | `u_roce_icrc` | hdr_axis_*<br/>＋hdr_out_crc | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid`、`hdr_out_crc` |
| `ecb_rdwr_ctrl_inst` | `本層邏輯` | host_ip_addr、pld_len | `host_ip_addr`、`pld_len` |
| `u_bootp` | `本層邏輯` | host_ip_addr、pld_len | `host_ip_addr`、`pld_len` |
| `u_evt_int` | `本層邏輯` | host_ip_addr、pld_len | `host_ip_addr`、`pld_len` |
| `APB（輸入）` | `ecb_rdwr_ctrl_inst` | APB | `i_apb_m2s_ecb` |
| `APB（輸入）` | `u_evt_int` | APB | `i_apb_m2s_evt`、`i_apb_m2s_ram` |
| `i_axis_*（輸入）` | `u_inp_axis_arb` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `其他（輸入）` | `u_bootp` | i_backward_compat_rev 等 10 條 | `i_backward_compat_rev`、`i_dev_mac_addr`、`i_eeprom_ip_addr`、`i_eeprom_ip_addr_vld`、`i_enum_data`、`i_hsb_stat`、`i_init_done`、`i_pkt_inc` …（共 10） |
| `其他（輸入）` | `u_axis_hdr` | header_be | `header_be` |
| `其他（輸入）` | `u_arp_ping_pkt_proc` | i_dev_mac_addr | `i_dev_mac_addr` |
| `其他（輸入）` | `u_evt_int` | i_evt_vec、i_ptp_hif | `i_evt_vec`、`i_ptp_hif` |
| `u_inp_axis_arb` | `u_arp_ping_pkt_proc` | lsi_axis_*、lsi_axis_vlan_* | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid`、`lsi_axis_vlan` |
| `u_inp_axis_arb` | `ecb_rdwr_ctrl_inst` | lsi_axis_*、lsi_axis_vlan_* | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid`、`lsi_axis_vlan` |
| `u_inp_axis_arb` | `u_bootp` | lsi_axis_* | `lsi_axis_tdata`、`lsi_axis_tkeep`、`lsi_axis_tlast`、`lsi_axis_tuser`、`lsi_axis_tvalid` |
| `u_arp_ping_pkt_proc` | `u_out_axis_arb` | lso_axis_* | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `ecb_rdwr_ctrl_inst` | `u_out_axis_arb` | lso_axis_* | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `u_bootp` | `u_out_axis_arb` | lso_axis_* | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `u_evt_int` | `u_out_axis_arb` | lso_axis_* | `lso_axis_tdata`、`lso_axis_tkeep`、`lso_axis_tlast`、`lso_axis_tuser`、`lso_axis_tvalid` |
| `ecb_rdwr_ctrl_inst` | `APB（輸出）` | APB | `o_apb_m2s_ecb` |
| `u_evt_int` | `APB（輸出）` | APB | `o_apb_m2s_evt` |
| `u_axis_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser` |
| `u_bootp` | `其他（輸出）` | o_dev_ip_addr | `o_dev_ip_addr` |
| `u_out_axis_arb` | `u_axis_hdr` | hdr_crc_*、out_axis_* 等 3 組<br/>＋hdr_en | `hdr_crc`、`hdr_en`、`out_axis_tdata`、`out_axis_tkeep`、`out_axis_tlast`、`out_axis_tuser`、`w_out_axis_tvalid` |
| `u_axis_buffer` | `本層邏輯` | wout_axis_*、wout_axis_thost_idx_* | `wout_axis_thost_idx`、`wout_axis_tvalid` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tvalid` |

</details>

## 埠

<details><summary>41 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s_ecb` | 輸入 | `apb_m2s` |
| `o_apb_s2m_ecb` | 輸出 | `apb_s2m` |
| `i_apb_m2s_evt` | 輸入 | `apb_m2s` |
| `o_apb_s2m_evt` | 輸出 | `apb_s2m` |
| `o_apb_m2s_evt` | 輸出 | `apb_m2s` |
| `i_apb_s2m_evt` | 輸入 | `apb_s2m` |
| `i_apb_m2s_ram` | 輸入 | `apb_m2s` |
| `o_apb_s2m_ram` | 輸出 | `apb_s2m` |
| `i_axis_tvalid` | 輸入 | `[NUM_HOST-1:0]` |
| `i_axis_tdata` | 輸入 | `[AXI_LS_DWIDTH-1:0]` |
| `i_axis_tlast` | 輸入 | `[NUM_HOST-1:0]` |
| `i_axis_tuser` | 輸入 | `[AXI_UWIDTH+NUM_LS_RX_INST-1:0]` |
| `i_axis_tkeep` | 輸入 | `[KEEP_LS_WIDTH-1:0]` |
| `o_axis_tready` | 輸出 | `[NUM_HOST-1:0]` |
| `i_ptp_clk` | 輸入 | 1 |
| `i_ptp_rst` | 輸入 | 1 |
| `i_ptp` | 輸入 | `[79:0]` |
| `i_ptp_hif` | 輸入 | `[79:0]` |
| `i_init_done` | 輸入 | 1 |
| `i_dev_mac_addr` | 輸入 | `[47:0]` |
| `i_eeprom_ip_addr` | 輸入 | `[31:0]` |
| `i_eeprom_ip_addr_vld` | 輸入 | 1 |
| `i_backward_compat_rev` | 輸入 | `[15:0]` |
| `i_hsb_stat` | 輸入 | `[7:0]` |
| `o_dev_ip_addr` | 輸出 | `[31:0]` |
| `i_enum_data` | 輸入 | `[295:0]` |
| `i_evt_vec` | 輸入 | `[31:0]` |
| `i_pps` | 輸入 | 1 |
| `i_pkt_inc` | 輸入 | `[NUM_HOST-1:0]` |
| `o_apb_m2s_ecb` | 輸出 | `apb_m2s` |
| `i_apb_s2m_ecb` | 輸入 | `apb_s2m` |
| `o_axis_tvalid` | 輸出 | `[NUM_HOST-1:0]` |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | `[AXI_UWIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `i_axis_tready` | 輸入 | `[NUM_HOST-1:0]` |

</details>

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_rx_ls_parser`
