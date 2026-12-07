# `dp_pkt_top`：Header 狀態機

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **Header 狀態機**

## 概要

**一個 FSM 服務所有 VP 與 host 埠。** IDLE 時 rrarb 選出 VP；LOAD_STS 到 CALC 逐拍讀這個 VP 的設定 word 並算出位址與 header 欄位；到 `fsm_cnt_target` 時做 commit 握手，同時啟動 `dp_pkt`（payload）與 `dp_pkt_hdr`（header）；STORE 回寫狀態 RAM；HDR_WAIT 等共用的 header 產生器空下來。中間封包只讀 7 個 word，而且 commit 可以等上一包快送完時才發生，所以 header 計算與上一包的傳送重疊。紅色是 preempt：有 frame 結束待送時放棄資料封包的計算，改送 metadata。

## 重點

- **一個 `roce_state` FSM 處理所有 VP 與 host 埠**，一次處理一個封包的 header；每個 VP 的進度存在狀態 RAM。
- **FSM 在 CALC 逐步讀設定 RAM 並算位址**，到 commit 點（`fsm_cnt_target`）才啟動 `dp_pkt` 與 `dp_pkt_hdr`；host 埠忙或 VP 沒有資料時 `fsm_cnt` 停在 commit 點。
- frame 中間的資料包讀 7 步（commit 點 `DUMP_CLK_CYCLES`），MAC / IP / checksum 取自 Eth RAM；frame 第一包、最後一包與 metadata 讀 18 步。
- **`fsm_preempt` 成立時 FSM 放棄目前資料包的計算回到 IDLE**，狀態 RAM 不寫回。
- **每個 frame 由資料包與一個 metadata 包組成**；metadata 用 RDMA WRITE with Immediate（opcode `0x2B`）。

## 圖

[![Header 狀態機](dp_pkt_top-fsm.svg)](dp_pkt_top-fsm.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 各狀態做什麼

**`roce_state`。** `fsm_cnt` 是讀設定 RAM 的步數，也是 CALC 內的時間軸。

| 狀態 | 做什麼 | 往下一個狀態 |
|---|---|---|
| IDLE | `axis_sif_arb`（rrarb）有選出的 VP（`sif_req`）時，記下 VP 編號 `sif_gnt_idx` 與 host 埠 `hif_gnt_idx`，送出狀態 RAM 讀取。同時累積各 VP 提早結束的 frame（`sif_eof`）。 | 有請求 → LOAD_STS |
| LOAD_STS | 等設定 RAM 第一筆讀出。決定這次送什麼：這個 VP 已有 frame 結束待處理（`sif_eof`）就送 **metadata**（`pkt_is_imm`，RDMA WRITE with Immediate），否則送資料；`pkt_len` = 暫存器 `dp_pkt_len`（page）換算成拍數。上一包的 CRC 已算好且 host 埠不忙時寫回 CRC RAM。 | 讀到資料 → GRANT |
| GRANT | `hdr_type = {imm, 1722B}`；決定這次要讀多少步（`fsm_cnt_max`：新 frame、最後一包或 metadata 讀 18 步，否則 7 步）與 commit 點（`fsm_cnt_target`，見下）；`dma_len` = metadata 128 byte，否則封包長度。 | → CALC |
| CALC | 每讀到一筆設定 `fsm_cnt` 加一，並跑位址計算管線（buffer 起點 + `PAGE_INC × buf_ptr`、`vaddr`、下一包位址、line end）。`fsm_cnt` = 15 把新的 PSN 寫回設定 RAM 的 `0x3C`；= 17 寫 Eth RAM。到 commit 點且條件成立時 **commit**：啟動 `dp_pkt` 搬 payload（`pkt_len_en`）與 `dp_pkt_hdr` 產生 header（`hdr_trigger`）。 | `fsm_cnt` 到 max 且已 commit → STORE |
| STORE | `fsm_cnt` ≥ 9 時把下一個狀態寫回狀態 RAM，更新 `sif_eof`（送完 metadata 清掉；資料包是 frame 最後一包時設起，下一輪就送 metadata）。 | → HDR_WAIT |
| HDR_WAIT | 等唯一的 header 產生器（`hdr_formation`）空下來。 | 不忙 → IDLE |

### commit 點（`fsm_cnt_target`）

| 情況 | commit 點 | 意義 |
|---|---|---|
| 這個 VP 第一次執行 | 18 | 所有設定讀完才送 |
| 單包模式（`md_disable`）且連續同一個 VP | 2 | 幾乎立刻送，背對背 |
| 新 frame、最後一包、metadata | 18 | header 要用到完整設定（MAC / IP / checksum） |
| 其他（frame 中間的資料包） | `DUMP_CLK_CYCLES`（4K 模式 7、非 4K 5） | 只需要位址相關的設定，其餘用 Eth RAM 快取 |

到 commit 點時若 host 埠還在送上一包（`pkt_len_en_stall`），或 VP 的資料還沒到（`commit_wait`），`fsm_cnt` 停住等（`fsm_cnt_hold`）；條件成立的那拍才真正 commit：
`pkt_commit = commit_pending && host 埠不忙 && 沒有 preempt && (metadata || VP 有資料)`。
因為 commit 可以等到上一包快送完才發生，header 的計算和上一包的傳送是重疊的。

### preempt（紅色路徑）

在 LOAD_STS / GRANT / CALC 處理**資料包**時，若同一個 host 埠上另一個 VP 的 frame 已經結束（`sif_eof` / `sif_wtlast`），或到 commit 點發現這個 VP 已沒有資料（`pkt_no_data_abort`），且 `hif_preempt` 允許，就放棄這次計算直接回 IDLE。
被放棄的 VP 狀態沒有寫回，下次輪到時重新計算。

## 相關

| 對象 | 關係 |
|---|---|
| [狀態 RAM（sts_ram）](dp_pkt_top-sts.md) | 讀（LOAD_STS）／回寫（STORE） |
| [CRC RAM（crc_ram）](dp_pkt_top-crcram.md) | 讀／回寫 |
| [Eth RAM（eth_ram）](dp_pkt_top-ethram.md) | 寫（fsm_cnt 17）／讀 |
