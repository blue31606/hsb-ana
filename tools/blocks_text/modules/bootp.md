### `bootp`

HSB 用 BOOTP 格式向 host 宣告自己，host 軟體的 `Enumerator` 收這些封包來找裝置。

#### 傳送

- 狀態機（[bootp.sv#L258–L302](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L258-L302)）：`IDLE` 等 `i_init` → `BOOTP_REQ` 觸發一個封包 → `BOOTP_WAIT` 等送完、換下一個 host 埠 → `BOOTP_RPT`。一輪（所有 host 埠各一次）還沒送完時立即送下一個；一輪送完後等下一個 PPS（`ptp_sync_vld` 是 PPS 經 `reg_cdc` 的結果）。PTP 計時器即使沒有同步也會自由執行、產生 PPS，所以 BOOTP 一定每秒重送。
- 每輪結束 `psn` 加 1。
- 目的：廣播 MAC / IP，UDP 12268 → 12267。
- BOOTP 本體 300 byte（`pld = 0x12C`）：op = 1、htype 1、hlen 6、xid = host 埠號、secs = PTP 秒的低 16 bit、**ciaddr = 這個埠目前的 IP**、chaddr = 本機 MAC（[bootp.sv#L236–L252](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L236-L252)）。vendor 欄位（[L344–L375](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L344-L375)）：

| 欄位 | 內容 |
|---|---|
| tag | `0xE0`、長度、`"NVDA"`、埠號、enumeration 版本 2 |
| backward compat rev | `HOLOLINK_BACKWARD_COMPAT_REV`（0x2603） |
| UUID | `HOLOLINK_def.svh` 的 `UUID` |
| 封包計數 | 這個 host 埠送出的封包數（24 bit，來自 `eth_pkt.o_pkt_inc`） |
| enumeration 資料 | board 版本、SN、HSB 版本等（`i_enum_data`） |
| PTP 時間 | |
| PSN | BOOTP 輪次 |
| `hsb_stat` | `[0]` = DPLL 啟用後收到 Sync（`ptp_top.o_ptp_en_sync_rx`） |

#### 接收

`rx_parser` 把 dest MAC = 本機、UDP dest 埠 = 12268 的封包歸為 BOOTP（不檢查 dest IP，因為 HSB 此時可能還沒有正確的 IP）。`bootp` 的輸入 `tready` 固定為 1；收到 op = 2（BOOTP reply）時，**不檢查 xid 或 chaddr**，直接取 byte 58–61（BOOTP `yiaddr`）當作收到它的 host 埠的 IP（[L454–L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L454-L460)）。

IP 來源：reset 時是預設 `192.168.0.2 + k`；之後**最後發生的事件勝出**：BOOTP reply 更新收到 reply 的那個 host 埠，EEPROM `ip_addr_vld` 上升緣更新所有埠（host 埠 k 用 EEPROM IP + k）。兩者在同一拍發生時 BOOTP reply 優先（[bootp.sv#L454–L466](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L454-L466)）。

## 注意事項

### CP-4

**低**｜任何送到 UDP 12268 的 BOOTP reply 都會改 IP，沒有 xid / chaddr 檢查

- 觸發條件：網路上有其他 BOOTP server 或惡意封包
- 確認方法：R
- 建議修正：比對 xid 與 chaddr
