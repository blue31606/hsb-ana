# `bridge_pkt_proc`

位置：[`HOLOLINK_top`](../README.md) › **`bridge_pkt_proc`**（`u_bridge_pkt_proc`）

原始碼：[`fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv)（786 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![bridge_pkt_proc block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](bridge_pkt_proc-logic.md) | bridge 模式的本層邏輯，分四部分。 |
| [暫存器](bridge_pkt_proc-regs.md) | `u_reg_map` 的位址與用途；總表 3 個暫存器 |

## 說明

定義 `BRIDGE_IF_INST` 時，HSB 不再是「感測器 → 封包」的轉換器，而是一個小型 Ethernet switch：SIF 介面被當作額外的 Ethernet 埠（例如接另一顆 PHY），封包在 host 埠與 SIF 埠之間轉送，並對 PTP 做透明時鐘（transparent clock）修正。

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`routing_table/routing_table.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv) | 240 | MAC 學習與查詢（CAM） |
| [`routing_table/bridge_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv) | 785 | 轉送、緩衝、PTP residence time |

實例：[`HOLOLINK_top.sv#L1168–L1330`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1168-L1330)。分析深度：兩個檔案逐行。**本 repo 的板級設定都沒有定義 `BRIDGE_IF_INST`**，這個模式沒有在任何板級上被使用。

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

### `bridge_pkt_proc`

#### 轉送規則

| 方向 | 規則 |
|---|---|
| host → SIF | 依 `routing_table` 查詢結果 |
| host → host | 查詢結果中的 host 位元 & `ctrl_reg[2h+1]`，並排除來源自己 |
| SIF → host | 不看 MAC：host `j` 接收 SIF `i` 的條件是 `ctrl_reg[2j+2][i] = 1`（訂閱）；PTP 封包改看 `ctrl_reg[0][j]`（廣播埠） |
| SIF → SIF | 不支援 |

一個來源只有在所有目的埠都不忙、緩衝也不快滿時才被授權（`will_rec` 檢查，[bridge_pkt_proc.sv#L408–L467](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L408-L467)），一次送到多個目的埠時同時寫入。仲裁分兩層：host 來源一個 `rrarb`、SIF 來源一個 `rrarb`，**host 的授權優先於 SIF**（`gnt_idx` 先取 SIF，再被 host 覆蓋，[bridge_pkt_proc.sv#L428–L435](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L428-L435)）。

#### 緩衝

| 緩衝 | 深度 | 模式 | 原始碼 |
|---|---|---|---|
| host RX（每個 host 埠） | `axis_buffer` 預設 256 筆（64-bit 時 2 KB） | `WAIT2SEND = 1`（整包收完才送） | [bridge_pkt_proc.sv#L184–L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L184-L206) |
| host TX（每個 host 埠） | `HOST_MTU × 2 / 拍寬` | `NO_BACKPRESSURE`，almost full = 一半 | [bridge_pkt_proc.sv#L564–L603](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L564-L603) |
| SIF TX（每個 SIF 埠） | 同上，雙時脈 | 同上 | [bridge_pkt_proc.sv#L670–L699](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L670-L699) |

SIF TX 的保護（[bridge_pkt_proc.sv#L705–L724](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L705-L724)）：SIF 端的 `tready` 連續 65535 拍（模擬時 4095 拍）為 0 時，`drop_sif_pkt` 拉高，之後強制 `tready = 1` 把資料丟掉，避免一個卡住的 SIF 埠擋住整個 bridge。

host → SIF 方向：host 封包要等 CAM 回應才知道去哪，所以 `bridge_pkt_proc` 在查詢期間對 `rx_parser` 背壓（`o_hif_axis_tready = 0`）。這是 `rx_parser` 唯一會被背壓的輸出。

#### PTP 透明時鐘

two-step 透明時鐘：把 Sync 與 Delay_Req 在 bridge 內停留的時間（residence time）加到對應的 Follow_Up 與 Delay_Resp 的 correctionField。

| 量測 | 開始 | 結束 | 寫進 | 原始碼 |
|---|---|---|---|---|
| host 端 Sync | `rx_parser` 判定收到 Sync（`i_ptp_sync_msg`） | **SIF 0** 送出 Sync 的第一拍（`tuser = 1`） | 轉往 SIF 的 Follow_Up | [bridge_pkt_proc.sv#L292–L315](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L292-L315) |
| SIF 端 Delay_Req | SIF `i` 收到 PTP multicast 封包 | `routing_table` 確認是 Delay_Req，並且它被轉往 host（`del_req_val`） | 轉往 SIF `i` 的 Delay_Resp | [bridge_pkt_proc.sv#L726–L750](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L726-L750) |

- 計時以 HIF 時脈拍數計（16 bit，`W_RES`），乘上 `default_inc`（每拍奈秒數，含 24 bit 小數）後取整數奈秒的低 24 bit（`W_NS_RES`）。
- 修正值放在 Ethernet frame 的 byte 22–27（`ptp_mask[223:176]`，[bridge_pkt_proc.sv#L752–L755](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L752-L755)）：14 byte Ethernet header + PTP header 的 offset 8，也就是 correctionField 的高 48 bit（整數奈秒）。**這個位置只對 Layer 2 PTP（EtherType `0x88F7`、沒有 VLAN）成立**；UDP / IPv4 上的 PTP 或帶 VLAN 的封包，修正會寫到錯誤的位置。
- 修正用 `axis_mask` 的 OR（見注意事項 2）。

### 暫存器

基底 `0x0600_0000`。`bridge_nctrl = 2 × NUM_HOST + 1`：

| Index | 說明 |
|---|---|
| 0 | `[NUM_HOST-1:0]` 哪些 host 埠是廣播 / PTP 埠 |
| 2h + 1 | host `h` 的封包可以轉給哪些 host 埠 |
| 2h + 2 | host `h` 訂閱哪些 SIF 埠 |

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `AXI_UWIDTH` | `17` |  |
| `NUM_HOST` | `2` |  |
| `NUM_SENSOR` | `8` |  |
| `SIF_DWIDTH` | `64` |  |
| `FREQ` | `156250000` | clock period in Hz |
| `HOST_MTU` | `4000` |  |
| `SYNC_CLK` | `0` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_bridge_pkt_proc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1270) | `AXI_DWIDTH = `HOST_WIDTH`、`NUM_HOST = `HOST_IF_INST`、`NUM_SENSOR = `BRIDGE_IF_INST`、`FREQ = `HIF_CLK_FREQ`、`SIF_DWIDTH = `DATAPATH_WIDTH`、`W_SIF_TX = SIF_TX_WIDTH`、`HOST_MTU = `HOST_MTU`、`SYNC_CLK = SYNC_CLK_HIF_APB` |

## 注意事項

1. 未知 unicast 一律丟棄；CAM 沒有老化與刪除，裝置更換 MAC 後要 reset 才能重新學習。（[BR-5](../system/issues.md)）
2. correctionField 的修正是用 `axis_mask` 的 **OR**（`OP = "OR"`），不是加法。只有在原本的 correctionField 對應位元為 0 時結果才等於相加；master 送來的 correctionField 與修正值有任何相同位元為 1 時，結果就錯（R：`axis_mask` 的 OR 分支是 `o_axis_tx_tdata |= mask`；`axis_mask` 只有 OR / AND，沒有加法）。（[BR-2](../system/issues.md)）
3. `rx_parser` 帶 VLAN 的 PTP 封包，messageType 從錯誤的 byte 讀出（見 [rx_parser 注意事項 3](../rx_parser/README.md#注意事項)），會影響這裡的 PTP 類型編碼。（[DP-3](../system/issues.md)）
4. residence time 只用 16 bit 拍數計：在 156.25 MHz 時超過約 419 µs 會回捲；奈秒值只保留 24 bit。（[BR-3](../system/issues.md)）
5. host 端 Sync 的 residence time 一律量到 **SIF 0** 送出為止；Sync 被送往其他 SIF 埠時也用這個值。（[BR-4](../system/issues.md)）
6. 未知 unicast 與一般 multicast（IPv4 / IPv6 multicast、mDNS 等）都會被丟棄，IPv6 的鄰居探索因此無法通過 bridge（推斷）。（[BR-5](../system/issues.md)）
7. **host RX 緩衝裝不下一個封包時，這個 host 埠的 bridge 路徑永久停擺。** `u_axis_hif_rx_buffer` 用 `axis_buffer` 預設值：256 筆（64-bit 時 2 KB）、`ALMOST_FULL_DEPTH = 224`、`NO_BACKPRESSURE = 0`、`WAIT2SEND = 1`，但它的 `o_axis_rx_tready` **沒有接**（[bridge_pkt_proc.sv#L199](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L199)）。送到 `rx_parser` 的 `o_hif_axis_tready` 只反映 CAM 查詢握手，不反映緩衝空間。於是 almost full 後 `gbx_axis_tready = 0`（[axis_buffer.sv#L220](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L220)），上游以為送出了，beat 卻沒有寫入；封包的 `tlast` 沒寫入就不算完整（`in_pkt_cnt` 只算寫入的 `tlast`，[L266](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L266)），`WAIT2SEND` 永遠不放行：（[BR-1](../system/issues.md)）
   - 緩衝裡只有這一個被截斷的封包時，計數停在 225，之後每個 beat 都被丟，直到 reset。
   - 前面還有完整封包時，它們送出後騰出空間，下一個封包被接在截斷的封包後面，送出一個合併的錯誤 frame；`dest_buffer` 的目的埠是每個輸入封包一筆，之後的路由全部錯開。

   觸發條件：64-bit 設定下大於約 1.8 KB 的單一封包，或輸出暫停（目的 TX 緩衝忙）時累積超過 224 個 beat。512-bit 時 224 個 beat 約 14 KB，大於 MTU，只有累積才會觸發。**`rx_parser` 不會因此被擋住**，ECB 等其他流量照常（R + M；模型見 [performance §7](../system/performance.md#7-rx_parser-讀出能力逐拍模型)）。
8. 仲裁固定讓 host 來源優先於 SIF 來源；host 流量持續時，SIF → host 的封包可能長時間等待。（[BR-6](../system/issues.md)）
9. **SIF 端 Delay_Req 的 `del_req_val` 永遠不會產生。** `eth_pkt` 以 `out_idx == 4` 判斷 Delay_Req 送出（[eth_pkt.sv#L303](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L303)、[#L307](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L307)），但 index 4 是 PAUSE，Bridge 是 index 5（[HOLOLINK_top.sv#L924–L929](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L924-L929)）。所以 Bridge 轉送的 Delay_Req 不會觸發 `rd_ptp_fifo`，上表「SIF 端 Delay_Req」的 residence time 量測不會照描述結束（R；影響需模擬確認）。（[BR-7](../system/issues.md)）
   另外，記錄 Delay_Req 來源的 `ptp_del_req_buffer`（`sc_fifo`，深度 `NUM_SENSOR*2`，[bridge_pkt_proc.sv#L761–L782](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L761-L782)）只在 `i_del_req_val[ptp_port]` 時讀出，而 `ptp_port` 寫死為 0（[L93](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L93)），`full` 沒接。目前（BR-7 未修）它在 `NUM_SENSOR*2` 個 Delay_Req 後就滿，之後的寫入被 `sc_fifo` 忽略（`wr_en = wr & ~full`）。就算 BR-7 修好，轉往 host 1 的 Delay_Req 也不會讓它讀出，留在 FIFO 前端的舊項目會在下一個 host 0 的 Delay_Req 時被當成目前的來源（R；後半為 I）。這是 `tools/scan_ports.py` 找到的。
10. **CAM 填滿後未命中會轉送到 entry 0 的埠。** 見上方 `routing_table` 表格（R）。（[BR-8](../system/issues.md)）
11. **學習請求在 host 查詢同時發生時會遺失。** SIF 端的仲裁器 `u_rrarb_sensor` 的 `idle` 固定為 1、`req = mac_valid`，授權 `mac_grant` 是組合邏輯，只要有 `mac_valid` 就會產生；而 `mac_valid` 在下一拍因 `mac_grant` 被清除。可是同一拍若有 host 查詢（`|i_mac_req`），`cam_wr` 被壓成 0，這筆學習就沒有寫入，也不會重試（[routing_table.sv#L94–L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L94-L96)、[#L148–L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L148-L158)、[#L193–L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L193-L202)）。每個 SIF 封包都會再觸發一次學習，所以後果只是那個 MAC 晚一個封包才學到（R）。（[BR-9](../system/issues.md)）

### BR-1

**高（啟用時）**｜host RX 緩衝的 `o_axis_rx_tready` 沒有接，almost full 後 beat 被靜默丟棄；被截斷的封包永遠不算完整，這個 host 埠的 bridge 路徑停擺或之後的 frame 合併、路由錯開，直到 reset。`rx_parser` 不受影響

- 模組：`bridge`
- 觸發條件：啟用 Bridge，64-bit 下單一封包 > 約 1.8 KB，或輸出暫停時累積 > 224 beat
- 確認方法：R + M
- 建議修正：接上 `o_axis_rx_tready` 並讓 `rx_parser` 尊重它；或 host RX 緩衝深度 ≥ 最大 MTU + 餘裕、改成整包丟棄

### BR-2

**中（啟用時）**｜透明時鐘用 OR 而不是加法修正 correctionField（`axis_mask` 的 `OP = "OR"`：`tdata \|= mask`）；原本的 correctionField 與修正值有任何相同位元為 1 時結果錯誤

- 模組：`bridge`
- 觸發條件：master 的 correctionField ≠ 0
- 確認方法：R
- 建議修正：加一個 48-bit 加法器；`axis_mask` 只有 OR / AND，沒有加法

### BR-3

**低**｜residence time 16 bit 拍數，> 419 µs 回捲；只保留 24 bit ns

- 模組：`bridge`
- 觸發條件：長時間排隊
- 確認方法：R
- 建議修正：擴寬計數器

### BR-4

**低**｜host 端 Sync 一律量到 SIF 0

- 模組：`bridge`
- 觸發條件：Sync 送往其他 SIF 埠
- 確認方法：R
- 建議修正：每埠各自量測

### BR-5

**低**｜只支援 Layer 2 PTP；未知 unicast 與一般 multicast 丟棄；CAM 不老化

- 模組：`bridge`
- 觸發條件：IPv6、mDNS、裝置換 MAC
- 確認方法：R
- 建議修正：依需求加入 flood 與老化

### BR-6

**低**｜host 來源固定優先於 SIF

- 模組：`bridge`
- 觸發條件：host 流量持續
- 確認方法：R
- 建議修正：round-robin

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) |  | [L112](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L112-L117) |
| `u_axis_hif_rx_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | for `gen_hif_rx`（i<NUM_HOST） | [L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L184-L189) |
| `dest_buffer` | [`sc_fifo`](../lib/sc_fifo.md) | for `gen_hif_rx`（i<NUM_HOST） | [L208](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L208-L211) |
| `u_rrarb_host` | [`rrarb`](../lib/rrarb.md) |  | [L397](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L397-L399) |
| `u_rrarb_sensor` | [`rrarb`](../lib/rrarb.md) |  | [L417](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L417-L419) |
| `u_axis_hif_tx_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | for `gen_hif_mux`（i<NUM_HOST） | [L575](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L575-L582) |
| `axis_ptp_mask` | [`axis_mask`](../lib/axis_mask.md) | for `gen_sif_mux`（i<NUM_SENSOR） | [L647](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L647-L651) |
| `u_axis_sif_tx_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | for `gen_sif_mux`（i<NUM_SENSOR） | [L670](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L670-L678) |
| `ptp_del_req_buffer` | [`sc_fifo`](../lib/sc_fifo.md) |  | [L761](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L761-L764) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_map` | `u_rrarb_host` | hif_req | `hif_req` |
| `u_reg_map` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `ptp_del_req_buffer` | `本層邏輯` | del_req_dval、del_req_val | `del_req_dval`、`del_req_val` |
| `dest_buffer` | `本層邏輯` | dest_empty | `dest_empty` |
| `dest_buffer` | `u_rrarb_host` | hif_req | `hif_req` |
| `dest_buffer` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `u_axis_hif_rx_buffer` | `u_axis_hif_tx_buffer` | hif_mux_axis_* | `hif_mux_axis_tdata`、`hif_mux_axis_tkeep`、`hif_mux_axis_tlast`、`hif_mux_axis_tvalid` |
| `u_axis_hif_rx_buffer` | `axis_ptp_mask` | sif_mux_axis_*<br/>＋ptp_mask | `ptp_mask`、`sif_mux_axis_tdata`、`sif_mux_axis_tkeep`、`sif_mux_axis_tlast`、`sif_mux_axis_tuser`、`sif_mux_axis_tvalid` |
| `u_axis_hif_rx_buffer` | `u_rrarb_host` | hif_req | `hif_req` |
| `u_axis_hif_rx_buffer` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `u_rrarb_host` | `本層邏輯` | hif_gnt | `hif_gnt` |
| `u_axis_hif_tx_buffer` | `u_rrarb_host` | hif_req | `hif_req` |
| `u_axis_hif_tx_buffer` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `其他（輸入）` | `本層邏輯` | i_chk_del_req 等 3 條 | `i_chk_del_req`、`i_dest_info`、`i_ptp_sync_msg` |
| `其他（輸入）` | `ptp_del_req_buffer` | rd_ptp_fifo、wr_ptp_fifo | `rd_ptp_fifo`、`wr_ptp_fifo` |
| `其他（輸入）` | `dest_buffer` | i_dest_port、i_dest_val | `i_dest_port`、`i_dest_val` |
| `i_hif_axis_*（輸入）` | `u_axis_hif_rx_buffer` | i_hif_axis_* | `i_hif_axis_tdata`、`i_hif_axis_tkeep`、`i_hif_axis_tlast`、`i_hif_axis_tuser`、`i_hif_axis_tvalid` |
| `i_sif_axis_*（輸入）` | `u_axis_hif_tx_buffer` | hif_mux_axis_* | `hif_mux_axis_tdata`、`hif_mux_axis_tkeep`、`hif_mux_axis_tlast`、`hif_mux_axis_tvalid` |
| `u_axis_hif_tx_buffer` | `o_hif_axis_*（輸出）` | o_hif_axis_* | `o_hif_axis_tdata`、`o_hif_axis_tkeep`、`o_hif_axis_tlast`、`o_hif_axis_tvalid` |
| `u_axis_sif_tx_buffer` | `o_sif_axis_*（輸出）` | o_sif_axis_* | `o_sif_axis_tdata`、`o_sif_axis_tkeep`、`o_sif_axis_tlast`、`o_sif_axis_tuser`、`o_sif_axis_tvalid` |
| `u_rrarb_sensor` | `本層邏輯` | sif_gnt、sif_gnt_idx | `sif_gnt`、`sif_gnt_idx` |
| `axis_ptp_mask` | `u_axis_sif_tx_buffer` | sif_tx_axis_* | `sif_tx_axis_tdata`、`sif_tx_axis_tkeep`、`sif_tx_axis_tlast`、`sif_tx_axis_tuser`、`sif_tx_axis_tvalid` |
| `u_axis_sif_tx_buffer` | `u_rrarb_host` | hif_req | `hif_req` |
| `u_axis_sif_tx_buffer` | `u_rrarb_sensor` | sif_req | `sif_req` |
| `本層邏輯` | `dest_buffer` | dest_val_reg | `dest_val_reg` |
| `本層邏輯` | `u_axis_hif_tx_buffer` | hif_mux_axis_* | `hif_mux_axis_tuser` |
| `本層邏輯` | `o_hif_axis_*（輸出）` | o_hif_axis_* | `o_hif_axis_tuser` |
| `本層邏輯` | `其他（輸出）` | o_mac_addr、o_mac_req | `o_mac_addr`、`o_mac_req` |
| `本層邏輯` | `ptp_del_req_buffer` | r_sif_gnt | `r_sif_gnt` |
| `本層邏輯` | `u_reg_map` | stat_reg | `stat_reg` |

</details>

## 埠

<details><summary>41 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_sif_clk` | 輸入 | `[NUM_SENSOR-1:0]` |
| `i_sif_rst` | 輸入 | `[NUM_SENSOR-1:0]` |
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_hif_axis_tvalid` | 輸入 | `[NUM_HOST-1:0]` |
| `i_hif_axis_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_hif_axis_tlast` | 輸入 | `[NUM_HOST-1:0]` |
| `i_hif_axis_tuser` | 輸入 | `[1:0]` |
| `i_hif_axis_tkeep` | 輸入 | `[KEEP_WIDTH-1:0]` |
| `o_hif_axis_tready` | 輸出 | `[NUM_HOST-1:0]` |
| `i_sif_axis_tvalid` | 輸入 | `[NUM_SENSOR-1:0]` |
| `i_sif_axis_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_sif_axis_tlast` | 輸入 | `[NUM_SENSOR-1:0]` |
| `i_sif_axis_tuser` | 輸入 | `[NUM_SENSOR-1:0]` |
| `i_sif_axis_tkeep` | 輸入 | `[KEEP_WIDTH-1:0]` |
| `o_sif_axis_tready` | 輸出 | `[NUM_SENSOR-1:0]` |
| `i_dest_info` | 輸入 | `[47:0]` |
| `i_ptp_sync_msg` | 輸入 | 1 |
| `i_chk_del_req` | 輸入 | `[NUM_SENSOR-1:0]` |
| `i_is_del_req` | 輸入 | `[NUM_SENSOR-1:0]` |
| `i_del_req_val` | 輸入 | `[NUM_HOST-1:0]` |
| `i_dest_port` | 輸入 | `[TOTAL_TX-1:0]` |
| `i_dest_val` | 輸入 | `[NUM_HOST-1:0]` |
| `o_mac_addr` | 輸出 | `[47:0]` |
| `o_mac_req` | 輸出 | `[NUM_HOST-1:0]` |
| `o_hif_axis_tvalid` | 輸出 | `[NUM_HOST-1:0]` |
| `o_hif_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_hif_axis_tlast` | 輸出 | `[NUM_HOST-1:0]` |
| `o_hif_axis_tuser` | 輸出 | `[AXI_UWIDTH-1:0]` |
| `o_hif_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `i_hif_axis_tready` | 輸入 | `[NUM_HOST-1:0]` |
| `o_sif_axis_tvalid` | 輸出 | `[NUM_SENSOR-1:0]` |
| `o_sif_axis_tdata` | 輸出 | `[SIF_DWIDTH-1:0]` |
| `o_sif_axis_tlast` | 輸出 | `[NUM_SENSOR-1:0]` |
| `o_sif_axis_tuser` | 輸出 | `[NUM_SENSOR-1:0]` |
| `o_sif_axis_tkeep` | 輸出 | `[W_SIF_KEEP-1:0]` |
| `i_sif_axis_tready` | 輸入 | `[NUM_SENSOR-1:0]` |

</details>

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_bridge_pkt_proc`
