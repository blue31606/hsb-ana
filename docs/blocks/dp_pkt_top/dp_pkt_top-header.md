# `dp_pkt_top`：Header 組裝

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **Header 組裝**

## 概要

FSM 讀設定、狀態、Eth RAM 與位址計算的結果，組成 RoCE（70 B）、CoE（46 B）、ImmDt 與 metadata 四種向量，位元組反轉後交給唯一一個 `hdr_formation` 依 header 類型逐拍送出；每個 host 埠的 `gen_hdr_mux` 再把 header 與 `dp_pkt` 的 payload 接成一個封包，經 `roce_icrc` 送往 `eth_pkt`。

## 重點

- `hdr_type` 選擇 RoCEv2 RDMA WRITE header（70 byte）或 CoE header（46 byte，EtherType `0x22F0`）。
- **RETH 位址 = 狀態 RAM 的 `vaddr << 7`**，VA[63:33] 取自設定 RAM 的 `PAGE_MSB`。
- IPv4 checksum 在 frame 第一包、最後一包與 metadata 時計算並存入 Eth RAM，frame 中間的資料包使用存下的值；資料包長度固定為 `dp_pkt_len`。
- **metadata 內容**：旗標、PSN、frame CRC、frame 開始的 PTP 時間、buffer 位址、frame 編號、目前 PTP 時間。

## 圖

[![Header 組裝](dp_pkt_top-header.svg)](dp_pkt_top-header.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### RoCE header（70 byte，`hdr_roce`）

依 byte 順序：

| 層 | 欄位 | 值 |
|---|---|---|
| Ethernet（14） | 目的 MAC / 來源 MAC / EtherType | host MAC（Eth RAM）／裝置 MAC／`0x0800` |
| IPv4（20） | version・IHL・DSCP・ECN | 4・5・0・0 |
| | total length | `dma_len + 60`（WRITE with IMM 時 `+ 64`） |
| | ID・flags・offset・TTL・protocol | 0・DF（`2`）・0・64・UDP（17） |
| | header checksum | Eth RAM 的快取值（見下） |
| | 來源 / 目的 IP | 裝置 IP／host IP |
| UDP（8） | 來源埠 / 目的埠 | 暫存器 `dp_pkt_dev_udp_port`／設定 RAM 的 host UDP 埠 |
| | length・checksum | `dma_len + 40`（IMM `+ 44`）・0（不使用） |
| BTH（12） | opcode | `0x2A` RDMA WRITE Only；metadata 或單包模式的最後一包用 `0x2B` WRITE Only with Immediate |
| | flags・P_Key・dest QP・PSN | 0・`0xFFFF`・設定 RAM 的 QP・狀態 RAM 的 PSN |
| RETH（16） | VA | `vaddr << 7`（page → byte），VA[63:33] 取設定 RAM 的 `PAGE_MSB[31:1]` |
| | R_Key・DMA length | 設定 RAM 的 R_Key・`dma_len`（metadata 固定 128） |

**ImmDt（4 byte）**：4K 模式 `{PSN[19:0], buf_ptr[11:0]}`，非 4K 模式 `{PSN[23:0], 6'h0, buf_ptr[1:0]}`——host 由此知道哪個 buffer 已經填滿。

**metadata 內容**（`wr_imm_data`）：旗標（bit 0 `unsync`：frame 與封包邊界沒對齊、補了 padding；bit 1 `bpw_only`）、PSN、`frame_crc`（整個 frame 的 CRC XOR `dp_pkt_crc_xor`）、frame 開始的 PTP 時間（`sof_ptp`）、這個 frame 的 buffer 位址、`frame_num`、目前 PTP 時間。

**IPv4 checksum 只算一次**：checksum 用 5 級加法樹算，把來源 / 目的 IP 和 payload 長度與固定欄位的和（常數 `0xC52D`）加總。它只在讀完整段設定的封包（frame 第一包、最後一包、metadata）時算，存進 Eth RAM；frame 中間的資料包直接沿用。這成立的前提是資料包長度固定——`dp_pkt` 每包一律送 `dp_pkt_len` 拍，資料不足時補 0。

### CoE header（46 byte，`hdr_coe`，1722B 模式）

不經 IP / UDP，直接是 Ethernet 封包：

| 欄位 | 值 |
|---|---|
| 目的 / 來源 MAC | host MAC／裝置 MAC |
| EtherType・subtype・sv | `0x22F0`・`0x82`・1 |
| stream ID | 固定 `0x0000_0000_AAAA_AAAA` |
| ACF 訊息型別・感測器 ID | `0x0C`・VP 編號 |
| 時間戳 | 目前 PTP 時間 64 bit |
| sequence number・channel | PSN[7:0]・設定 RAM QP[5:0] |
| flags[3:0] | 1 = frame 開始（新 frame）、2 = frame 結束（metadata / 單包最後一包） |
| flags[7:4] | 1 = 這包結束在 line 邊界 |
| frame 編號・byte offset | `frame_num[1:0]`・位址[27:0] |

RTL 中 VLAN 與 line type 欄位被註解掉，VLAN 改由 `eth_pkt` 依 `tuser` 插入。
