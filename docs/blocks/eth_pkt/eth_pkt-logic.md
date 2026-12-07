# `eth_pkt`：資料封包間隔・MAC 逾時・統計

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](README.md) › **資料封包間隔・MAC 逾時・統計**

## 概要

Data Plane 封包間隔控制、MAC 逾時偵測與統計計數。

## 運作

本層邏輯圍繞仲裁器 `u_data_cmd_arb`（`axis_arb`，`ARB_TYPE = "PRIORITY"`，`SKID = 5'b01011`）的前後。

#### 輸入 0 的背靠背間隔

**`data0_tlast_r` 在輸入 0 的 tlast 成交後拉高一拍（且不連續兩拍）。** 這一拍中，輸入 0 的 `tvalid` 送進仲裁器前被遮掉（`i_axis_tvalid_mux[0] = tvalid[0] & ~data0_tlast_r`），回給上游的 `tready[0]` 也被遮掉。結果是輸入 0 每個封包結束後至少空一拍，仲裁器可在這一拍改選其他輸入。

#### PTP 送出通知

仲裁輸出的封包最後一拍成交、且來源索引 `arb_idx == 1` 時，`o_ptp_val` 拉高一拍。

#### 下游停滯時丟棄

| 訊號 | 行為 |
|---|---|
| `tready_cnt` | 暫存級 `u_arb_axis_reg` 的 ready（`w_arb_axis_tready`）為 0 時每拍加 1，數到全 1 後停住；ready 為 1 時清 0。寬度 16 位（`SIMULATION` 時 12 位）。 |
| `drop_pkt` | `tready_cnt` 為全 1 時下一拍為 1。 |
| `arb_axis_tready` | `drop_pkt` 為 1 時強制為 1：仲裁器輸出持續被接受，但資料不進暫存級，等於丟棄。 |
| `sop` / `sop_r` | 追蹤輸出端是否在封包第一拍；`sop_r` 是延一拍的版本，供 64 位元資料寬度的 Delay_Req 偵測使用。 |
| `o_pkt_inc` | 暫存級接受一個封包的最後一拍時拉高一拍（送出封包計數）。 |

#### 輸出

仲裁輸出經 `u_arb_axis_reg` 暫存，來源索引一起帶著（`arb_pipe[0]`）。之後依 `VLAN_DISABLE` 直接輸出或插入 VLAN tag（見模組頁「條件分支」）；`o_del_req_val` 依資料寬度從輸出資料判斷 PTP Delay_Req。
