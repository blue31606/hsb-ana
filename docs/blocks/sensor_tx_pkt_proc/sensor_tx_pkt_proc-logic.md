# `sensor_tx_pkt_proc`：依 QP 分流

位置：[`HOLOLINK_top`](../README.md) › [`sensor_tx_pkt_proc`](README.md) › **依 QP 分流**

## 概要

**依 BTH 的目的 QP 分流**：`QP[8:1] == i + 1` 的封包送往第 i 個感測器 TX。

## 運作

### 前處理（每個 host 埠一份）

1. `stx_axis_drop`（`axis_drop`）：丟掉封包開頭 `HDR_BYTES` byte 的 header（Ethernet / IP / UDP / BTH）。`i_dest_info[56:49]`（目的 QP 的 [8:1]）放在 `tuser` 跟著資料走，下游 `tready` 固定 1。
2. `stx_axis_drop_tail`（`axis_drop_tail`）：丟掉封包最後 4 byte（ICRC），`tuser` 一樣跟著走。

#### 分流（本層邏輯）

**每個 sensor TX 輸出 `i` 是一個 `always_comb`：預設全 0**；逐一檢查每個 host 埠 `j`，若 `raw_axis_tuser[j] == i + 1` 且 `raw_axis_tvalid[j]`，就把該 host 埠的 tvalid / tdata / tlast / tkeep 接到輸出 `i`（`tuser` 輸出為 0）。迴圈中後面的 `j` 會覆蓋前面的，所以多個 host 埠同時送往同一個 sensor 時取編號最大者。

| QP[8:1] | 送往 |
|---|---|
| 1 | sensor TX 0 |
| 2 | sensor TX 1 |
| … | … |
| 0 或大於 `NUM_SENSOR` | 不送往任何輸出 |

沒有 tready 回壓：輸出的 tready 不影響前處理。
