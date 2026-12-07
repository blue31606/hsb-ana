# `rx_ls_parser`

位置：[`HOLOLINK_top`](../README.md) › **`rx_ls_parser`**（`u_rx_ls_parser`）

## 功能綜觀

控制平面（低速，8 位元寬）的封包處理中心，整個 IP 一份，服務所有 host 埠。

收集各 host 埠送來的低速封包，交給四個處理器：ECB 暫存器讀寫、ARP / ping、BOOTP、周邊事件通知。處理器產生的回應統一加上 Ethernet / IPv4 / UDP header 與 ICRC，送回對應的 host 埠。ECB 處理器同時是存取全部暫存器的 APB master。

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
| 本層邏輯：本層邏輯 | — | 低速（控制面）回覆封包共用一條輸出路徑，這裡做三件事。 |

### `u_inp_axis_arb`（axis_arb）

在多個 host 埠的低速輸入之間仲裁，選出一個封包同時送給 ARP / ping、ECB 與 BOOTP 三個處理器；各處理器依封包內容判斷是否由自己處理。

### `u_arp_ping_pkt_proc`（arp_ping_pkt_proc）

回應 ARP 請求與 ICMP echo（ping）：比對目的位址為本機時，產生完整的回應封包。

### `ecb_rdwr_ctrl_inst`（ecb_rdwr_ctrl）

ECB（暫存器讀寫）命令處理器。解析 host 送來的讀寫命令，以 APB master 存取 IP 內的暫存器，再產生回應封包的 payload 與 header 欄位。

### `u_bootp`（bootp）

BOOTP 用戶端：週期性送出 BOOTP request 宣告本機（含板級資訊與版本），收到 reply 時取得 IP 位址並輸出為 `o_dev_ip_addr`。

### `u_evt_int`（ctrl_bus_evt_int）

周邊事件通知：`i_evt_vec` 中的事件（例如 I2C / SPI 交易完成）依 APB 設定觸發，產生帶時間戳的通知封包送往 host。

### `u_out_axis_arb`（axis_arb）

在四個回應來源（ARP / ping、ECB、BOOTP、事件）之間仲裁，選出的封包連同它的 header 資訊送往 `u_axis_hdr`。

### `u_axis_hdr`（axis_hdr）

依選中來源給的 header 欄位，在 payload 前面組上 Ethernet / IP / UDP（以及 RoCE 的 BTH 類）header；ARP / ping 已是完整封包，不加 header。

### `u_roce_icrc`（roce_icrc）

計算 ICRC 並附加在需要的回應封包尾端。

### `u_axis_buffer`（axis_buffer）

回應封包的輸出緩衝，存滿整包後送出，並帶著目的 host 埠索引；本層邏輯依索引把封包送到對應的 `o_axis_*`。

### 本層邏輯：本層邏輯

低速（控制面）回覆封包共用一條輸出路徑，這裡做三件事。(1) 每個產生回覆的子模組（ECB、BOOTP、事件中斷）各自提供目的 host IP 與 payload 長度，依目前送出的來源 `out_axis_idx` 選一組（`hif_ip_addr`、`hdr_pld_len`）給 `u_axis_hdr` 組 IP / UDP header；ARP / ping 回覆自己帶完整 header，所以這兩項填 0。(2) 組好的封包經 `u_axis_buffer` 緩衝後，依封包附帶的 host 索引 `wout_axis_thost_idx` 只把 `tvalid` 送到那一個 host 埠的 `o_axis_tvalid[i]`，並把該埠的 `tready` 接回——資料匯流排對所有埠共用，以 valid 選埠。

## 運作機制

| 步驟 | 行為 | 原始碼 |
|---|---|---|
| 輸入仲裁 | `axis_arb`（round-robin，依 host，有 skid）。輸出 `o_axis_idx` 記下來源 host，回應時用它選本機 MAC / IP 與輸出埠 |  |
| 分派 | `tuser[5:0]` 是 `rx_parser` 產生的 one-hot 類別；只有對應處理器的 `tvalid` 拉高，`tready` 也只看那個處理器 |  |
| 輸出仲裁 | 4 個來源（ECB、事件、BOOTP、ARP/Ping）round-robin |  |
| Header | ARP / Ping / Loopback 自帶完整封包（`hdr_en = 0`）；其他來源只給 payload 與位址欄位，這裡組 42 byte header |  |
| ICRC | RoCE-ECB 的回應經 `roce_icrc` 附加 ICRC |  |
| 輸出緩衝 | `axis_buffer`：8 bit → HIF 寬度、深度 2 × MTU、`WAIT2SEND = 1`（store-and-forward） |  |
| 輸出 | 資料線所有 host 共用，`tvalid` 只對目標 host 拉高，`tready` 也只取目標 host 的 |  |

組出的 header：

| 層 | 欄位 |
|---|---|
| Ethernet | dest = 請求者 MAC、src = 本機 MAC（依來源 host）、type `0x0800` |
| IPv4 | version 4、IHL 5、DSCP / ECN 0、total length = payload + 28、ID 0、flags `010`（DF）、TTL 64、protocol 17 |
| UDP | src = 本機埠、dest = 請求者埠、length = payload + 8、checksum 0 |

IPv4 checksum 用 4 級管線算 `src IP + dst IP + 0xC52D + pld_len`，常數與 `dp_pkt_top` 相同（見 [dp_pkt_top §7](../dp_pkt_top/README.md#rocev2-header)）。每個封包開始時 `ipv4_chksum_state` 先數 4 拍，等 checksum 算好才放行輸出。

### 暫存器

| 區塊 | 基底 | 內容 |
|---|---|---|
| ECB | `0x0000_0300` | `ecb_addr_lsb`（0x04）、`ecb_addr_msb`（0x08）、`ecb_rkey`（0x0C）、`ecb_pkey`（0x10）、`ecb_dest_qp`（0x14）：RoCE-ECB 回應用 |

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_rx_ls_parser`）
