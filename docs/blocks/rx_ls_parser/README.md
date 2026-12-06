# `rx_ls_parser`

位置：[`HOLOLINK_top`](../README.md) › **`rx_ls_parser`**（`u_rx_ls_parser`）

## 功能綜觀

控制平面（低速，8 位元寬）的封包處理中心，整個 IP 一份，服務所有 host 埠。

收集各 host 埠送來的低速封包，交給四個處理器：ECB 暫存器讀寫、ARP / ping、BOOTP、周邊事件通知。處理器產生的回應統一加上 Ethernet / IPv4 / UDP header 與 ICRC，送回對應的 host 埠。ECB 處理器同時是存取全部暫存器的 APB master。

原始碼：[`fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv)（644 行）。分類：封包資料路徑。

## 方塊圖

[![rx_ls_parser block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_inp_axis_arb` | [`axis_arb`](../lib/axis_arb.md) | 在多個 host 埠的低速輸入之間仲裁，選出一個封包同時送給 ARP / ping、ECB 與 BOOTP 三個處理器 |
| `u_arp_ping_pkt_proc` | [`arp_ping_pkt_proc`](arp_ping_pkt_proc.md) | 回應 ARP 請求與 ICMP echo（ping）：比對目的位址為本機時，產生完整的回應封包。 |
| `ecb_rdwr_ctrl_inst` | [`ecb_rdwr_ctrl`](ecb_rdwr_ctrl.md) | ECB（暫存器讀寫）命令處理器。 |
| `u_bootp` | [`bootp`](bootp.md) | BOOTP 用戶端：週期性送出 BOOTP request 宣告本機（含板級資訊與版本）… |
| `u_evt_int` | [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) | 周邊事件通知：`i_evt_vec` 中的事件（例如 I2C / SPI 交易完成）依 APB 設定觸發… |
| `u_out_axis_arb` | [`axis_arb`](../lib/axis_arb.md) | 在四個回應來源（ARP / ping、ECB、BOOTP、事件）之間仲裁… |
| `u_axis_hdr` | [`axis_hdr`](../lib/axis_hdr.md) | 依選中來源給的 header 欄位… |
| `u_roce_icrc` | [`roce_icrc`](../lib/roce_icrc.md) | 計算 ICRC 並附加在需要的回應封包尾端。 |
| `u_axis_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | 回應封包的輸出緩衝，存滿整包後送出，並帶著目的 host 埠索引 |
| 本層邏輯「本層邏輯」 | — | 低速（控制面）回覆封包共用一條輸出路徑，這裡做三件事。 |

### `u_inp_axis_arb`（axis_arb）

在多個 host 埠的低速輸入之間仲裁，選出一個封包同時送給 ARP / ping、ECB 與 BOOTP 三個處理器；各處理器依封包內容判斷是否由自己處理。

- 輸入來自：埠 `i_axis_*`（i_axis_*）
- 輸出送往：`u_arp_ping_pkt_proc`（lsi_axis_*、lsi_axis_vlan_*）；`ecb_rdwr_ctrl_inst`（lsi_axis_*、lsi_axis_vlan_*）；`u_bootp`（lsi_axis_*）
- 參數：`N_INPT = NUM_HOST`、`W_DATA = AXI_LS_DWIDTH`、`W_USER = AXI_UWIDTH+NUM_LS_RX_INST`、`ARB_TYPE = "ROUND_ROBIN"`、`SKID = '1`
- 原始碼：[L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L145-L151)

### `u_arp_ping_pkt_proc`（arp_ping_pkt_proc）

回應 ARP 請求與 ICMP echo（ping）：比對目的位址為本機時，產生完整的回應封包。

- 輸入來自：本模組的輸入埠（i_dev_mac_addr）；`u_inp_axis_arb`（lsi_axis_*、lsi_axis_vlan_*）
- 輸出送往：`u_out_axis_arb`（lso_axis_*）
- 參數：`AXI_DWIDTH = AXI_LS_DWIDTH`、`W_USER = W_NUM_HOST+AXI_UWIDTH`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L178-L183)

### `ecb_rdwr_ctrl_inst`（ecb_rdwr_ctrl）

ECB（暫存器讀寫）命令處理器。解析 host 送來的讀寫命令，以 APB master 存取 IP 內的暫存器，再產生回應封包的 payload 與 header 欄位。

- 輸入來自：埠 `APB`（APB）；`u_inp_axis_arb`（lsi_axis_*、lsi_axis_vlan_*）
- 輸出送往：`u_axis_hdr`（hdr_crc_*、＋header_be）；本層邏輯「本層邏輯」（host_ip_addr、pld_len）；`u_out_axis_arb`（lso_axis_*）；埠 `APB`（APB）
- 參數：`AXI_DWIDTH = AXI_LS_DWIDTH`、`W_USER = AXI_UWIDTH+W_NUM_HOST`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L219-L224)

### `u_bootp`（bootp）

BOOTP 用戶端：週期性送出 BOOTP request 宣告本機（含板級資訊與版本），收到 reply 時取得 IP 位址並輸出為 `o_dev_ip_addr`。

- 輸入來自：本模組的輸入埠（i_backward_compat_rev 等 10 條）；`u_inp_axis_arb`（lsi_axis_*）
- 輸出送往：`u_axis_hdr`（header_be）；本層邏輯「本層邏輯」（host_ip_addr、pld_len）；`u_out_axis_arb`（lso_axis_*）；本模組的輸出埠（o_dev_ip_addr）
- 參數：`IP_DEFAULT = 32'hC0A80002`、`AXI_DWIDTH = AXI_LS_DWIDTH`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L263](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L263-L269)

### `u_evt_int`（ctrl_bus_evt_int）

周邊事件通知：`i_evt_vec` 中的事件（例如 I2C / SPI 交易完成）依 APB 設定觸發，產生帶時間戳的通知封包送往 host。

- 輸入來自：埠 `APB`（APB）；本模組的輸入埠（i_evt_vec、i_ptp_hif）
- 輸出送往：`u_axis_hdr`（header_be）；本層邏輯「本層邏輯」（host_ip_addr、pld_len）；`u_out_axis_arb`（lso_axis_*）；埠 `APB`（APB）
- 參數：`AXI_DWIDTH = AXI_LS_DWIDTH`、`W_EVENT = 32`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L309](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L309-L314)

### `u_out_axis_arb`（axis_arb）

在四個回應來源（ARP / ping、ECB、BOOTP、事件）之間仲裁，選出的封包連同它的 header 資訊送往 `u_axis_hdr`。

- 輸入來自：`u_arp_ping_pkt_proc`（lso_axis_*）；`ecb_rdwr_ctrl_inst`（lso_axis_*）；`u_bootp`（lso_axis_*）；`u_evt_int`（lso_axis_*）
- 輸出送往：`u_axis_hdr`（hdr_crc_*、out_axis_* 等 3 組、＋hdr_en）
- 參數：`N_INPT = NUM_LS_TX_INST`、`W_DATA = AXI_LS_DWIDTH`、`W_USER = W_NUM_HOST+AXI_UWIDTH`、`ARB_TYPE = "ROUND_ROBIN"`、`SKID = '1`
- 原始碼：[L357](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L357-L363)

### `u_axis_hdr`（axis_hdr）

依選中來源給的 header 欄位，在 payload 前面組上 Ethernet / IP / UDP（以及 RoCE 的 BTH 類）header；ARP / ping 已是完整封包，不加 header。

- 輸入來自：`ecb_rdwr_ctrl_inst`（hdr_crc_*、＋header_be）；`u_bootp`（header_be）；`u_evt_int`（header_be）；本模組的輸入埠（header_be）；`u_out_axis_arb`（hdr_crc_*、out_axis_* 等 3 組、＋hdr_en）
- 輸出送往：`u_roce_icrc`（hdr_axis_*、＋hdr_out_crc）
- 參數：`HDR_WIDTH = 336`、`DWIDTH = AXI_LS_DWIDTH`、`W_USER = W_NUM_HOST + 1 + AXI_UWIDTH`
- 原始碼：[L528](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L528-L532)

### `u_roce_icrc`（roce_icrc）

計算 ICRC 並附加在需要的回應封包尾端。

- 輸入來自：`u_axis_hdr`（hdr_axis_*、＋hdr_out_crc）
- 輸出送往：`u_axis_buffer`（crc_axis_*）
- 參數：`W_DATA = AXI_LS_DWIDTH`、`W_USER = W_NUM_HOST+AXI_UWIDTH`
- 原始碼：[L564](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L564-L567)

### `u_axis_buffer`（axis_buffer）

回應封包的輸出緩衝，存滿整包後送出，並帶著目的 host 埠索引；本層邏輯依索引把封包送到對應的 `o_axis_*`。

- 輸入來自：`u_roce_icrc`（crc_axis_*）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；本層邏輯「本層邏輯」（wout_axis_*、wout_axis_thost_idx_*）
- 參數：`IN_DWIDTH = AXI_LS_DWIDTH`、`OUT_DWIDTH = AXI_DWIDTH`、`WAIT2SEND = 1`、`BUF_DEPTH = FIFO_DEPTH`、`W_USER = W_NUM_HOST+AXI_UWIDTH`
- 原始碼：[L596](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L596-L602)

### 本層邏輯「本層邏輯」

低速（控制面）回覆封包共用一條輸出路徑，這裡做三件事。(1) 每個產生回覆的子模組（ECB、BOOTP、事件中斷）各自提供目的 host IP 與 payload 長度，依目前送出的來源 `out_axis_idx` 選一組（`hif_ip_addr`、`hdr_pld_len`）給 `u_axis_hdr` 組 IP / UDP header；ARP / ping 回覆自己帶完整 header，所以這兩項填 0。(2) 組好的封包經 `u_axis_buffer` 緩衝後，依封包附帶的 host 索引 `wout_axis_thost_idx` 只把 `tvalid` 送到那一個 host 埠的 `o_axis_tvalid[i]`，並把該埠的 `tready` 接回——資料匯流排對所有埠共用，以 valid 選埠。

- 輸入來自：`ecb_rdwr_ctrl_inst`（host_ip_addr、pld_len）；`u_bootp`（host_ip_addr、pld_len）；`u_evt_int`（host_ip_addr、pld_len）；`u_axis_buffer`（wout_axis_*、wout_axis_thost_idx_*）
- 輸出送往：埠 `o_axis_*`（o_axis_*）
- 詳細說明：[本層邏輯](rx_ls_parser-logic.md)

## 運作細節

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`rx_parser/rx_ls_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv) | 643 | 輸入 / 輸出仲裁、UDP header 組裝 |
| [`ecb/ecb_rdwr_ctrl.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv) | 776 | ECB 暫存器讀寫協定 |
| [`ecb/ecb_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_pkg.sv) | 33 | 命令碼 |
| [`bootp/bootp.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv) | 481 | 裝置宣告（enumeration）與 IP 指派 |
| [`rx_parser/arp_ping_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv) | 279 | ARP、ICMP echo、UDP loopback |
| `ctrl_bus_evt_int` | | 中斷封包（只送不收），見 [event.md](../rx_ls_parser/ctrl_bus_evt_int.md) |

實例：[`HOLOLINK_top.sv#L466`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L466)。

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

IPv4 checksum 用 4 級管線算 `src IP + dst IP + 0xC52D + pld_len`（[rx_ls_parser.sv#L499–L514](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L499-L514)），常數與 `dp_pkt_top` 相同（見 [dp_pkt_top §7](../dp_pkt_top/README.md#rocev2-header)）。每個封包開始時 `ipv4_chksum_state` 先數 4 拍，等 checksum 算好才放行輸出。

### 暫存器

| 區塊 | 基底 | 內容 |
|---|---|---|
| ECB | `0x0000_0300` | `ecb_addr_lsb`（0x04）、`ecb_addr_msb`（0x08）、`ecb_rkey`（0x0C）、`ecb_pkey`（0x10）、`ecb_dest_qp`（0x14）：RoCE-ECB 回應用 |

## 參考

<details markdown="1"><summary>參數（10）</summary>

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

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_rx_ls_parser`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L477) | `AXI_DWIDTH = `HOST_WIDTH`、`AXI_UWIDTH = VLAN_TUSER`、`AXI_LS_DWIDTH = 8`、`ENUM_DWIDTH = ENUM_DWIDTH`、`MTU = `HOST_MTU`、`NUM_LS_RX_INST = NUM_LS_RX_INST`、`NUM_LS_TX_INST = NUM_LS_TX_INST`、`NUM_HOST = `HOST_IF_INST`、`UUID = `UUID`、`SYNC_CLK = SYNC_CLK_HIF_APB` |

</details>

<details markdown="1"><summary>連線明細（29）</summary>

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

<details markdown="1"><summary>埠（41）</summary>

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

被誰使用：[`HOLOLINK_top`](../README.md)（`u_rx_ls_parser`）
