# `roce_icrc`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › **`roce_icrc`**（`u_roce_icrc`）

## 功能綜觀

RoCEv2 ICRC 的計算與附加：封包複製一份去掉 Ethernet header、遮蔽規定的欄位後計算 CRC-32，原封包讀到尾端時把 ICRC 附加上去。

## 方塊圖

[![roce_icrc block view](roce_icrc.svg)](roce_icrc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `axis_drop_hdr` | [`axis_drop`](axis_drop.md) | 去掉 ICRC 不涵蓋的封包開頭（Ethernet header），只把要計算 CRC 的部分往下送。 |
| `axis_mask_data` | [`axis_mask`](axis_mask.md) | 把 ICRC 規定要遮蔽的欄位（IP TTL / TOS / checksum、UDP checksum、BTH 保留位元等）改成全 1。 |
| `u_axis_reg_crc` | [`axis_reg`](axis_reg.md) | CRC 計算前的暫存級。 |
| `eth_crc_inst` | [`lfsr_hc`](lfsr_hc.md) | 並行 CRC-32 計算：每拍依 `crc_s` 與資料算出 `crc_next`。 |
| `crc_buffer` | [`reg_fifo`](reg_fifo.md) | 每個封包一筆：存算好的 ICRC，等原封包讀到結尾時取出附加。 |
| `u_axis_reg_ftr` | [`axis_reg`](axis_reg.md) | 原封包（未遮蔽、未去 header）的暫存級，與 CRC 計算路徑並行。 |
| `axis_append_ftr` | [`axis_ftr`](axis_ftr.md) | 在原封包尾端附加 4 byte ICRC（`crc_en` 為 0 的封包不附加），輸出到 `o_axis_tx_*`。 |
| 本層邏輯：本層邏輯 | — | RoCEv2 ICRC 計算。 |

### `axis_drop_hdr`（axis_drop）

去掉 ICRC 不涵蓋的封包開頭（Ethernet header），只把要計算 CRC 的部分往下送。

### `axis_mask_data`（axis_mask）

把 ICRC 規定要遮蔽的欄位（IP TTL / TOS / checksum、UDP checksum、BTH 保留位元等）改成全 1。

### `u_axis_reg_crc`（axis_reg）

CRC 計算前的暫存級。

### `eth_crc_inst`（lfsr_hc）

並行 CRC-32 計算：每拍依 `crc_s` 與資料算出 `crc_next`。

### `crc_buffer`（reg_fifo）

每個封包一筆：存算好的 ICRC，等原封包讀到結尾時取出附加。

### `u_axis_reg_ftr`（axis_reg）

原封包（未遮蔽、未去 header）的暫存級，與 CRC 計算路徑並行。

### `axis_append_ftr`（axis_ftr）

在原封包尾端附加 4 byte ICRC（`crc_en` 為 0 的封包不附加），輸出到 `o_axis_tx_*`。

### 本層邏輯：本層邏輯

RoCEv2 ICRC 計算。進來的封包先經 `axis_mask_data` 把 IP / UDP / BTH 中規定不參與 ICRC 的欄位（TTL、checksum、FECN 等）以 `mask`（由六段 `hdr_mask` 組成）蓋成 1，再進 CRC：每個成交的 beat 由 `eth_crc_inst` 算出「累積到第 j 個 byte」的 `crc_next[j]`，`crc_s` 存整拍之後的值；最後一拍依 `tkeep` 找到最後一個有效 byte，取該位置的 CRC 取反成 `fcs_w`。`tkeep_reduced` 把幾種已知的 RoCE 尾拍長度（WRITE、WRITE IMM、AETH）對應成固定樣式。算好的 ICRC 寫進 `crc_buffer`，資料路徑到封包尾端時（`crc_pkt_done`）彈出，附加到封包後面。

## 運作機制

RoCEv2 的 ICRC 是 CRC-32，計算範圍從 IP header 開始，前面加上一個 8 byte 全 1 的「假 LRH」，並把傳輸途中會改變的欄位當作全 1。

實作：

1. `axis_drop` 去掉 Ethernet header 的前 6 byte（dest MAC），剩下的 8 byte（src MAC + EtherType）正好佔住假 LRH 的位置。
2. `axis_mask`（OR）把這些位置設成全 1：

   | 遮罩 | 欄位 |
   |---|---|
   | 8 byte | 假 LRH |
   | IPv4 TOS | DSCP / ECN |
   | IPv4 TTL、checksum | |
   | UDP checksum | |
   | BTH F / B / Rsrv6 | |

3. **CRC 計算**：`W_KEEP` 個 `lfsr_hc` 平行計算「這一拍的前 1、2、…、`W_KEEP` byte」之後的 CRC 狀態。整拍有效時用最後一個更新狀態；最後一拍依有效 byte 數選對應的那一個，取反後就是 ICRC。
4. **最後一拍只支援固定的幾種長度**：`tkeep` 必須等於以下其中之一，否則當成整拍有效：

   | 封包 | 計算範圍（扣掉 6 byte） | 64-bit 時最後一拍 | 512-bit 時最後一拍 |
   |---|---|---|---|
   | RDMA WRITE（header 70 + n × 128） | 64 + n × 128 | 8 byte（整拍） | 64 byte（整拍） |
   | WRITE with Immediate（74 + n × 128） | 68 + n × 128 | 4 byte | 4 byte |
   | 32 byte frame 的 WRITE with Immediate | 100 | 4 byte | 36 byte |
   | ACK（BTH + AETH） | 52 | 4 byte | 52 byte |

5. 原始資料經 4 級 `axis_reg` 延遲線對齊，CRC 存進 2 筆的 `reg_fifo`；同時在途的 CRC 達 2 個時暫停接收新封包（`fifo_tready`）。最後用 `axis_ftr` 在封包尾端附加 4 byte ICRC。
6. `i_crc_en = 0` 的封包（例如 1722B CoE）直接通過，不附加 ICRC。

## 相關

被誰使用：[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_roce_icrc`）；[`roce_ack`](../rx_parser/roce_ack.md)（`u_roce_icrc`）；[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_roce_icrc`）
