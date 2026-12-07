# `bridge_pkt_proc`

位置：[`HOLOLINK_top`](../README.md) › **`bridge_pkt_proc`**（`u_bridge_pkt_proc`）

## 功能綜觀

Bridge 模式（定義 `BRIDGE_IF_INST`）的封包轉送，整個 IP 一份。

此模式下感測器介面被當作額外的 Ethernet 埠：host 埠收到的封包依 `routing_table` 查得的目的地送往感測器介面或其他 host 埠，感測器介面收到的封包送往 host 埠；PTP Delay_Req / Delay_Resp 另有對應處理。

## 方塊圖

[![bridge_pkt_proc block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | bridge 的 APB 暫存器：轉送設定與統計。 |
| `u_axis_hif_rx_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | 每個 host 埠一份的接收緩衝：存下 host 送來的封包，等目的地決定後送往感測器介面或其他 host 埠。 |
| `dest_buffer` | [`sc_fifo`](../lib/sc_fifo.md) | 每個 host 埠一份、每個封包一筆的目的地 FIFO：存 `rx_parser` 查得的目的埠，與封包資料一起讀出。 |
| `u_rrarb_host` | [`rrarb`](../lib/rrarb.md) | 輪流授權要送往 host 埠的來源。 |
| `u_rrarb_sensor` | [`rrarb`](../lib/rrarb.md) | 輪流授權要送往感測器介面的來源，並輸出授權索引。 |
| `u_axis_hif_tx_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | 每個 host 埠一份的送出緩衝：收集感測器介面或其他 host 埠轉來的封包，送往 `o_hif_axis_*`。 |
| `axis_ptp_mask` | [`axis_mask`](../lib/axis_mask.md) | 每個感測器介面一份：轉送 PTP 封包時，依 `ptp_mask` 改寫封包中的指定位元組（例如 PTP 欄位）。 |
| `u_axis_sif_tx_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | 每個感測器介面一份的送出緩衝，輸出到 `o_sif_axis_*`。 |
| `ptp_del_req_buffer` | [`sc_fifo`](../lib/sc_fifo.md) | 記錄感測器端送出的 PTP Delay_Req，供本層邏輯在轉送 Delay_Resp 時比對回應的對象。 |
| 本層邏輯：本層邏輯 | — | bridge 模式的本層邏輯，分四部分。 |

### `u_reg_map`（s_apb_reg）

bridge 的 APB 暫存器：轉送設定與統計。

### `u_axis_hif_rx_buffer`（axis_buffer）

每個 host 埠一份的接收緩衝：存下 host 送來的封包，等目的地決定後送往感測器介面或其他 host 埠。

### `dest_buffer`（sc_fifo）

每個 host 埠一份、每個封包一筆的目的地 FIFO：存 `rx_parser` 查得的目的埠，與封包資料一起讀出。

### `u_rrarb_host`（rrarb）

輪流授權要送往 host 埠的來源。

### `u_rrarb_sensor`（rrarb）

輪流授權要送往感測器介面的來源，並輸出授權索引。

### `u_axis_hif_tx_buffer`（axis_buffer）

每個 host 埠一份的送出緩衝：收集感測器介面或其他 host 埠轉來的封包，送往 `o_hif_axis_*`。

### `axis_ptp_mask`（axis_mask）

每個感測器介面一份：轉送 PTP 封包時，依 `ptp_mask` 改寫封包中的指定位元組（例如 PTP 欄位）。

### `u_axis_sif_tx_buffer`（axis_buffer）

每個感測器介面一份的送出緩衝，輸出到 `o_sif_axis_*`。

### `ptp_del_req_buffer`（sc_fifo）

記錄感測器端送出的 PTP Delay_Req，供本層邏輯在轉送 Delay_Resp 時比對回應的對象。

### 本層邏輯：本層邏輯

bridge 模式的本層邏輯，分四部分。(1) host 端目的地查詢：每個 host 埠封包第一拍時發 `mac_req`，把目的 MAC 送 CAM 查詢（`o_mac_addr`）；CAM 回應前若封包已結束（或是單拍封包）就拉低 `hif_axis_tready` 反壓，等回應（`i_dest_val` 上升）才放行。查到的 `dest_info` 若是廣播，只有 `ctrl_reg[0]` 中該埠允許廣播時才送，否則清 0（丟棄）。(2) 輸出仲裁：sensor 與 host 兩組 rrarb 的授權合成 `gnt_idx`（host 優先覆蓋），`sif_tx_busy` / `hif_tx_busy` 記錄各輸出埠是否正在被一個封包佔用，封包結束（`tx_eop`）時清除；host buffer 讀出時用 `dest_buf_rd_active` 從 `dest_buffer` 取出該包的目的地。(3) PTP 駐留時間（transparent clock）：host 側在收到 Sync 時開始計時 `hif_res_time`，SIF 送出 PTP 封包時停止，乘上 `default_inc` 得到 `hif_correction_val`；SIF 側 `sif_res_time` 對 Delay_Req 做相同處理，結果用來修正 PTP 的 correctionField。(4) `r_sif_gnt` 把 SIF 授權延遲 `IS_PTP_DEL` 拍，對齊 `ptp_del_req_buffer` 的判斷結果；狀態暫存器目前固定為 0。

## 運作機制

Bridge 模式下被移除：`packetizer`、`dp_pkt_top`、`sensor_tx_pkt_proc`、`tx_stream_buffer`、`pause_gen`；`ptp_top` 的 TX 被關掉（只收不送）。

### 架構

```mermaid
flowchart LR
  HRX(["host 埠 RX<br/>rx_parser.o_btx<br/>（dest MAC ≠ 本機）"])
  SRX(["SIF RX[n]<br/>axis_buffer 2×MTU"])
  RT["routing_table<br/>64 筆 CAM<br/>key = MAC、data = SIF 埠"]
  BP["bridge_pkt_proc<br/>仲裁・多工・PTP 修正"]
  HTX(["host 埠 TX<br/>eth_pkt 第 5 埠"])
  STX(["SIF TX[n]"])
  SRX -- "學習 src MAC" --> RT
  HRX -- "查 dest MAC" --> RT --> BP
  HRX --> BP
  SRX --> BP
  BP --> HTX & STX
```

### 轉送規則

| 方向 | 規則 |
|---|---|
| host → SIF | 依 `routing_table` 查詢結果 |
| host → host | 查詢結果中的 host 位元 & `ctrl_reg[2h+1]`，並排除來源自己 |
| SIF → host | 不看 MAC：host `j` 接收 SIF `i` 的條件是 `ctrl_reg[2j+2][i] = 1`（訂閱）；PTP 封包改看 `ctrl_reg[0][j]`（廣播埠） |
| SIF → SIF | 不支援 |

一個來源只有在所有目的埠都不忙、緩衝也不快滿時才被授權（`will_rec` 檢查），一次送到多個目的埠時同時寫入。仲裁分兩層：host 來源一個 `rrarb`、SIF 來源一個 `rrarb`，**host 的授權優先於 SIF**（`gnt_idx` 先取 SIF，再被 host 覆蓋）。

### 緩衝

| 緩衝 | 深度 | 模式 | 原始碼 |
|---|---|---|---|
| host RX（每個 host 埠） | `axis_buffer` 預設 256 筆（64-bit 時 2 KB） | `WAIT2SEND = 1`（整包收完才送） |  |
| host TX（每個 host 埠） | `HOST_MTU × 2 / 拍寬` | `NO_BACKPRESSURE`，almost full = 一半 |  |
| SIF TX（每個 SIF 埠） | 同上，雙時脈 | 同上 |  |

SIF TX 的保護：SIF 端的 `tready` 連續 65535 拍（模擬時 4095 拍）為 0 時，`drop_sif_pkt` 拉高，之後強制 `tready = 1` 把資料丟掉。

host → SIF 方向：host 封包要等 CAM 回應才知道去哪，所以 `bridge_pkt_proc` 在查詢期間對 `rx_parser` 背壓（`o_hif_axis_tready = 0`）。這是 `rx_parser` 唯一會被背壓的輸出。

### PTP 透明時鐘

two-step 透明時鐘：把 Sync 與 Delay_Req 在 bridge 內停留的時間（residence time）加到對應的 Follow_Up 與 Delay_Resp 的 correctionField。

| 量測 | 開始 | 結束 | 寫進 | 原始碼 |
|---|---|---|---|---|
| host 端 Sync | `rx_parser` 判定收到 Sync（`i_ptp_sync_msg`） | **SIF 0** 送出 Sync 的第一拍（`tuser = 1`） | 轉往 SIF 的 Follow_Up |  |
| SIF 端 Delay_Req | SIF `i` 收到 PTP multicast 封包 | `routing_table` 確認是 Delay_Req，並且它被轉往 host（`del_req_val`） | 轉往 SIF `i` 的 Delay_Resp |  |

- 計時以 HIF 時脈拍數計（16 bit，`W_RES`），乘上 `default_inc`（每拍奈秒數，含 24 bit 小數）後取整數奈秒的低 24 bit（`W_NS_RES`）。
- 修正值放在 Ethernet frame 的 byte 22–27（`ptp_mask[223:176]`）：14 byte Ethernet header + PTP header 的 offset 8，也就是 correctionField 的高 48 bit（整數奈秒）。這是 Layer 2 PTP（EtherType `0x88F7`、沒有 VLAN）封包中 correctionField 的位置；修正一律寫在這個固定 byte 位置。
- 修正用 `axis_mask` 的 OR。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只改變本模組自己邏輯的條件：定義了 `SIMULATION`、`else`：未定義 SIMULATION。

設定值：

- `SIMULATION`：各板級都未定義

## 暫存器

[暫存器位址與欄位](bridge_pkt_proc-regs.md)：`u_reg_map`，共 3 個暫存器。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_bridge_pkt_proc`）
