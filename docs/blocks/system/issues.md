# 問題清單

[← top view](../README.md)

## 分級

| 等級 | 定義 |
|---|---|
| **高** | 正常設定下就可能觸發，造成資料錯誤、資料遺失或功能卡住，而且不容易從 host 端察覺 |
| **中** | 需要特定設定、邊界條件、或不正常的網路狀況才會觸發；觸發後影響明顯 |
| **低** | 影響小、只在少用的功能或極端條件下出現，或有明確的軟體迴避方式 |
| **註** | 註解、命名、死碼、沒有接的訊號；不影響功能 |

方法代號沿用 VERIFICATION：**R** 讀 RTL、**X** 與 host 軟體交叉比對、**I** 推斷、**N** 已用 數值驗證 確認、**M** 已用逐拍模型重現。

每一項放在所屬模組頁的「注意事項」，包含觸發條件、確認方法、建議修正、對應的定向測試設計與修正草稿。**沒有任何一項經過模擬或硬體確認**；修正草稿與定向測試都沒有編譯過。

## 總表

| ID | 等級 | 模組 | 問題 |
|---|---|---|---|
| [BR-1](../bridge_pkt_proc/README.md#br-1) | 高（啟用時） | `bridge_pkt_proc` | host RX 緩衝的 `o_axis_rx_tready` 沒有接，almost full 後 beat 被靜默丟棄；被截斷的封包永遠不算完整，這個 host 埠的 bridge 路徑停擺或之後的 frame 合併、路由錯開，直到 reset。`rx_parser` 不受影響 |
| [BR-2](../bridge_pkt_proc/README.md#br-2) | 中（啟用時） | `bridge_pkt_proc` | 透明時鐘用 OR 而不是加法修正 correctionField（`axis_mask` 的 `OP = "OR"`：`tdata \|= mask`）；原本的 correctionField 與修正值有任何相同位元為 1 時結果錯誤 |
| [BR-3](../bridge_pkt_proc/README.md#br-3) | 低 | `bridge_pkt_proc` | residence time 16 bit 拍數，> 419 µs 回捲；只保留 24 bit ns |
| [BR-4](../bridge_pkt_proc/README.md#br-4) | 低 | `bridge_pkt_proc` | host 端 Sync 一律量到 SIF 0 |
| [BR-5](../bridge_pkt_proc/README.md#br-5) | 低 | `bridge_pkt_proc` | 只支援 Layer 2 PTP；未知 unicast 與一般 multicast 丟棄；CAM 不老化 |
| [BR-6](../bridge_pkt_proc/README.md#br-6) | 低 | `bridge_pkt_proc` | host 來源固定優先於 SIF |
| [BR-7](../eth_pkt/README.md#br-7) | 中（啟用時） | `eth_pkt` | `o_del_req_val` 用 `out_idx == 4`（PAUSE）判斷，Bridge 是 index 5；Bridge 轉送的 Delay_Req 不會停止 residence time 量測；記錄來源的 `ptp_del_req_buffer` 只依 host 0 讀出（`ptp_port = 0`），轉往 host 1 的 Delay_Req 會讓它錯位 |
| [BR-8](../lib/cam.md#br-8) | 中（啟用時） | `cam` | 未命中時輸出 `ram[0]`；CAM 填滿 64 筆後，未知目的位址都送往 entry 0 的埠 |
| [BR-9](../routing_table/README.md#br-9) | 低 | `routing_table` | SIF 學習請求與 host 查詢同一拍時，授權照給、寫入被壓掉，學習遺失 |
| [CP-1](../rx_ls_parser/README.md#cp-1) | 低 | `rx_ls_parser` | 封包在 pair 中途結束仍執行一次 APB 存取；只帶 1 組的 `WR_BLOCK`（14 byte payload，frame 56 byte）被補到 60 byte 時，多出的 4 byte 0 會觸發一次寫往位址 0（`glb_scratch`）的額外存取 |
| [CP-2](../rx_ls_parser/README.md#cp-2) | 低 | `rx_ls_parser` | 寫入命令沒有 `ACK_REQUEST` 時不回應 |
| [CP-3](../rx_ls_parser/README.md#cp-3) | 低 | `rx_ls_parser` | `cmd_dout` 跨時脈沒有同步器 |
| [CP-4](../rx_ls_parser/bootp.md#cp-4) | 低 | `bootp` | 任何送到 UDP 12268 的 BOOTP reply 都會改 IP，沒有 xid / chaddr 檢查 |
| [CP-5](../rx_ls_parser/README.md#cp-5) | 低 | `rx_ls_parser` | 所有 host 埠共用一個 `rx_ls_parser`：輸入以封包為單位 round-robin（`u_inp_axis_arb`），ECB / ARP / BOOTP 引擎與輸出仲裁（`u_out_axis_arb`）都只有一份，一個埠的長 `WR_BLOCK` 會擋住其他埠的 ARP / Ping |
| [CP-6](../lib/reg_cdc.md#cp-6) | 低 | `reg_cdc` | 握手進行中的更新會遺失；`s_apb_reg` 所有控制暫存器共用 `reg_wdval` 觸發，所以連續寫同一區塊的**不同**暫存器也會遺失 |
| [DP-1](../rx_parser/README.md#dp-1) | 中 | `rx_parser` | 輸入 FIFO 滿時丟 beat，但 `in_pkt_cnt` 照樣計入被丟的 `tlast`；之後每個封包都配到前一包的 metadata、`WAIT2SEND` 失效，**直到 reset** |
| [DP-2](../rx_parser/README.md#dp-2) | 中 | `rx_parser` | metadata FIFO（32 筆）比資料 FIFO（128–256 個最小封包）先滿；三個 metadata FIFO 寫入時間不同、各自丟，彼此錯開 |
| [DP-3](../rx_parser/README.md#dp-3) | 中 | `rx_parser` | 帶 VLAN 的 PTP 封包從 byte 14 讀 messageType（那是 VLAN TCI） |
| [DP-4](../rx_parser/README.md#dp-4) | 低 | `rx_parser` | 分類不檢查 EtherType == 0x0800 |
| [DP-5](../packetizer_top/packetizer.md#dp-5) | 中 | `packetizer` | `latency_cnt` 只有 3 bit，`latency ≥ 9` 時 FSM 停在 `WAIT` |
| [DP-6](../packetizer_top/packetizer.md#dp-6) | 低 | `packetizer` | `last_buf` 只用 VP 0 的 `tlast`（`out_is_last = o_axis_tvalid[0] && o_axis_tlast[0] && ...`）遞減；只用 VP 1 以上時每個 frame 只加不減，2 個 frame 後 `last_tready = 0`，SIF 輸入永久停住 |
| [DP-7](../packetizer_top/packetizer.md#dp-7) | 低 | `packetizer` | 串流中寫設定 RAM 會打亂當前 line 的排程 |
| [DP-8](../packetizer_top/packetizer.md#dp-8) | 中 | `packetizer` | VP FIFO 不反壓；`dp_pkt_top` 長時間不讀某個 VP 時整個 SIF 輸入被停住 |
| [DP-9](../dp_pkt_top/dp_pkt.md#dp-9) | 低 | `dp_pkt` | 不檢查 VP `tvalid`，VP 中途斷流時把無效資料當 payload |
| [DP-10](../dp_pkt_top/dp_pkt_ts.md#dp-10) | 低 | `dp_pkt_ts` | 每 VP 4 筆的 SOF 時間戳環狀 RAM 用 2-bit 指標，沒有滿的檢查：第 5 個未讀的 SOF 覆寫最舊的一筆，該 frame 的 metadata 拿到 4 個 frame 之後的時間戳（之後的 frame 不受影響）。前端 `reg_fifo` 滿時不寫入，SOF 遺失 |
| [DP-11](../dp_pkt_top/README.md#dp-11) | 低 | `dp_pkt_top` | 同一個 VP 被多個 host 的 `vp_mask` 選中時只送給編號最大的 host |
| [DP-12](../dp_pkt_top/README.md#dp-12) | 中 | `dp_pkt_top` | buffer 環不能跨 8 GB 對齊邊界：RTL 位址是 26-bit page 運算，`VA[63:33]` 固定取 `DP_PAGE_MSB[31:1]`，跨界時 `VA[32:0]` 回捲；host 只檢查最高 page 編號放得進 32 bit |
| [DP-13](../eth_pkt/README.md#dp-13) | 低 | `eth_pkt` | 逾時恢復時 MAC 送出「停住那一刻的封包開頭 + 仲裁器當下封包的後半段」接成的一個 frame |
| [DP-14](../lib/roce_icrc.md#dp-14) | 低 | `roce_icrc` | 只支援固定幾種最後一拍長度；沒有方程式的資料寬度靜默不算 CRC |
| [DP-15](../rx_parser/README.md#dp-15) | 中（S10） | `rx_parser` | n 拍封包讀出需要 n + 1 拍；512-bit / 201.42 MHz 時連續短封包的讀出比 100G 線速慢，輸入緩衝逐漸填滿，接著觸發 DP-1、DP-2 |
| [DP-16](../dp_pkt_top/README.md#dp-16) | 低 | `dp_pkt_top` | 只有一個 VP 送往某個 host 時，`hif_sif_mask` / `hif_sif_unserved` / `hif_sif_served` 三個暫存器形成以 6 拍為週期的振盪，`sif_req` 每 6 拍被遮住 3 拍；下一個封包的準備最多晚 3 拍，相位隨封包長度鎖住（512 bit、MTU 1500：每包 30 拍而不是 28，75.6 vs 81.0 Gb/s） |
| [NT-1](../README.md#nt-1) | 註 | `HOLOLINK_top` | `eth_pkt` 輸入埠的註解順序與實際不符（[overview §6](../system/overview.md#6-eth_pkt-輸入埠分配)） |
| [NT-2](../rx_ls_parser/README.md#nt-2) | 註 | `rx_ls_parser` | `ecb_addr_lsb` / `ecb_addr_msb` 註解寫反 |
| [NT-3](../rx_parser/README.md#nt-3) | 註 | `rx_parser` | `inst_dec_stat_rst` 借用 `eth_pkt_ctrl` 常數；`lpbk_udp_port` 暫存器沒有作用 |
| [NT-4](../rx_parser/roce_ack.md#nt-4) | 註 | `roce_ack` | 錯誤注入註解寫第 8 個，實際第 257 個（第一個封包只清除計數） |
| [NT-5](../packetizer_top/packetizer.md#nt-5) | 註 | `packetizer` | `PACK_DELAY` 死碼；暫存器跨到 SIF 時脈而非 HIF |
| [NT-6](../dp_pkt_top/dp_pkt.md#nt-6) | 註 | `dp_pkt` | `ROCE_WR_IMM` 死碼；檔頭的設定 RAM 註解過時；`dp_pkt_1722B` 暫存器沒有使用；`dp_pkt_len` reset 值只用低 8 bit |
| [NT-7](../ptp_top/dpll.md#nt-7) | 註 | `dpll` | 增益註解與實際（暫存器）不符；`ptp_ctrl_pcp`、`i_enable` 沒有作用 |
| [NT-8](../i2c_ctrl_fsm/i2c.md#nt-8) | 註 | `i2c` | `status[2]` 名為 arbitration lost，實際是逾時 |
| [NT-9](../uart_ctrl_fsm/uart.md#nt-9) | 註 | `uart` | 埠註解寫 16x oversampling，參數是 8 |
| [NT-10](../eeprom_info/README.md#nt-10) | 註 | `eeprom_info` | 檔頭寫 CRC 多項式 0xB0，程式是 0x8C（N） |
| [NT-11](../tx_stream_buffer/README.md#nt-11) | 註 | `tx_stream_buffer` | `HALF_SECOND` heartbeat 沒有使用 |
| [NT-14](../rx_ls_parser/ctrl_bus_evt_int.md#nt-14) | 註 | `ctrl_bus_evt_int` | `event_vec` bit 2、3 在 `HOLOLINK_top` 是 0，實際值在 `ctrl_bus_evt_int` 內取代 |
| [NT-15](../i2c_ctrl_fsm/i2c.md#nt-15) | 註 | `i2c` | host 檢查 I2C `status[1]`（`I2C_FSM_ERR`），RTL 把這一位固定為 0（`stat_reg[0][1]`，[i2c_ctrl_fsm.sv#L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L103)），host 的這個錯誤分支不會發生（`tools/check_host_regs.py --reads`） |
| [PE-1](../spi_ctrl_fsm/README.md#pe-1) | 中 | `spi_ctrl_fsm` | 只讀不寫（`num_cmd = num_wr = 0`）的交易永遠不開始，`busy` 一直為 1，只能整體 reset |
| [PE-2](../spi_ctrl_fsm/spi.md#pe-2) | 中 | `spi` | `turnaround_len ≥ 33` 時 TURNAROUND 永不結束 |
| [PE-3](../uart_ctrl_fsm/uart.md#pe-3) | 中 | `uart` | 接收端等完整 stop bit 才結束，只有最後一個 tick 剛好看到下降緣才接著收；對方稍快且連續送出時漏掉下一個 start bit，之後錯位 |
| [PE-4](../uart_ctrl_fsm/uart.md#pe-4) | 低 | `uart` | 取樣點約在 bit 的 5/8；2 stop bit 不檢查第二個；假 start bit 仍佔用一整個 frame |
| [PE-5](../i2c_ctrl_fsm/i2c.md#pe-5) | 中 | `i2c` | host 的 `set_i2c_clock()` 不分板級固定寫 `clk_cnt = 0x19`，APB 50 / 100 MHz 的板級上 SCL 約 1 / 2 MHz |
| [PE-6](../i2c_ctrl_fsm/i2c.md#pe-6) | 低 | `i2c` | 10-bit 位址讀取在 repeated start 後走 `I2C_RS_10b_DEV_ADDR → I2C_RS_DEV_ADDR`，又寫出一次低 8 bit 位址；I2C 規格在 Sr 後只送第一個位址 byte（讀取位元為 1） |
| [PE-7](../eeprom_info/README.md#pe-7) | 中 | `eeprom_info` | EEPROM 不存在時 MAC 變成 I2C 資料緩衝 RAM 的上電內容（多數 FPGA 為 0），不保留預設 `CA:FE:C0:FF:EE:00`；`eeprom_info` 不檢查 NACK |
| [PE-8](../eeprom_info/README.md#pe-8) | 低 | `eeprom_info` | CRC 計算跳過 byte 255 又檢查是否為 0，正確燒錄的 EEPROM 約 99.6 % 判為錯誤；`eeprom_crc_err` 沒有接 |
| [PE-11](../data_gen/README.md#pe-11) | 低 | `data_gen` | `timer = 0` 時不循環；`window_size < W_KEEP` 時沒有 `tlast`；中途停止時收尾拍可能未被接受就撤回 |
| [PE-16](../rx_ls_parser/ctrl_bus_evt_int.md#pe-16) | 低 | `ctrl_bus_evt_int` | `ctrl_evt_apb_timeout` 以 APB 時脈計數（`timer_cnt` 在 `i_aclk = i_apb_clk` 上加一），host 卻固定用 51.2 ns 換算（`APB_TIMEOUT_SCALE = 1 / 51.2e-9`、`0x3937` 註解「750us」），這只對 19.53 MHz 的 APB 成立。PYNQ（50 MHz）的實際逾時是預期的 0.41 倍，S10（100 MHz）是 0.20 倍；I2C 等事件序列可能在 host 認為還沒逾時前就被中止並觸發錯誤事件 |
| [PE-17](../i2c_ctrl_fsm/i2c.md#pe-17) | 低 | `i2c` | I2C、SPI 控制器的輸入沒有同步器（UART 有）；CPNX100、NV MIPI 板級在 `hif_clk` 上同步後送進 APB 時脈的控制器，MPF200 直接接 I/O，只有 S10 在 APB 時脈上同步 |
| [PT-1](../ptp_top/README.md#pt-1) | 中 | `ptp_top` | 沒有 BMCA、忽略 Announce，多個 master 時被輪流拉動 |
| [PT-2](../ptp_top/README.md#pt-2) | 低 | `ptp_top` | correctionField 只用低 24 bit，offset / delay 加上後超過約 ±8.4 ms 會回捲（負值本身處理正確） |
| [PT-3](../ptp_top/README.md#pt-3) | 低 | `ptp_top` | offset 只取 24 bit，> ±8.4 ms 回捲 |
| [PT-4](../ptp_top/README.md#pt-4) | 低 | `ptp_top` | P2P / gPTP 不支援 one-step Pdelay_Resp |
| [PT-5](../ptp_top/README.md#pt-5) | 低 | `ptp_top` | Delay 量測與 Sync 之間沒有配對，用最近一次 Sync 的值 |
| [PT-6](../ptp_top/README.md#pt-6) | 低 | `ptp_top` | 秒只有 32 bit，2106 年回捲 |
| [PT-7](../lib/streaming_cdc.md#pt-7) | 低 | `streaming_cdc` | HIF 端的 PTP 時間固定晚 3–4 個 HIF 時脈（10G 板級 19.2–25.6 ns、S10 14.9–19.9 ns、PYNQ 9.3–12.4 ns），再加最多 1 個 PTP 時脈的取樣保持；沒有補償 |
| [TX-1](../rx_parser/roce_ack.md#tx-1) | 中（啟用時） | `roce_ack` | 重複封包（`psn < psn_exp`）不回 ACK；InfiniBand 規格要求 responder 對重複請求重新回應 |
| [TX-2](../rx_parser/roce_ack.md#tx-2) | 中（啟用時） | `roce_ack` | 第一個 ACK 的 PSN 取自狀態 RAM 的 reset 值 0，不是封包的 PSN；requester 若不接受而重送，重送的封包被當成重複（TX-1），之後永遠沒有回應 |
| [TX-3](../rx_parser/roce_ack.md#tx-3) | 低（啟用時） | `roce_ack` | PSN 比較是 24-bit 無號，不處理回捲：回捲後超前的封包被當成重複（不送 NAK），回捲前的舊封包被當成超前（送 sequence error NAK） |
| [TX-4](../rx_parser/roce_ack.md#tx-4) | 低（啟用時） | `roce_ack` | IPv4 checksum 增量更新在借位時差 2 |
| [TX-5](../rx_parser/roce_ack.md#tx-5) | 低（啟用時） | `roce_ack` | 感測器選擇的 QP 位元範圍不同（`[7:1]` vs `[8:1]`） |
| [TX-6](../sensor_tx_pkt_proc/README.md#tx-6) | 低（啟用時） | `sensor_tx_pkt_proc` | header 長度寫死 54 byte，RC WRITE 的 16 byte RETH 留在送給感測器的資料裡 |
| [TX-7](../sensor_tx_pkt_proc/README.md#tx-7) | 中 | `sensor_tx_pkt_proc` | 路徑沒有 `tready`（`axis_buffer_tx` 的 `gbx_axis_tready` 寫死 1），FIFO 滿時遺失 beat；`tlast` 遺失時兩個封包接成一個。不會造成之後的封包永久錯位 |
| [TX-8](../README.md#tx-8) | 中 | `HOLOLINK_top` | 每個 `pause_gen` 都接 `tx_pause_quanta[0]`，其他 SIF TX 的 quanta 無效 |
| [TX-9](../tx_stream_buffer/README.md#tx-9) | 低 | `tx_stream_buffer` | `saw_overflow` 判斷早一格，且預填期間溢位不記錄 |
| [TX-10](../rx_parser/roce_ack.md#tx-10) | 低（啟用時） | `roce_ack` | host QP RAM 固定 2 個 word，SIF TX 2 以上與 0、1 共用 host QP / RNR timer |

## 需要確認的地方

| 項目 | 說明 |
|---|---|
| 階層名稱 | 以 `tools/check_tests.py` 逐層確認：`gen_pack_inst` 外層是 `` `ifdef `` 而不是 if-generate，所以 `u_dut.gen_pack_inst[0]` 正確 |
| ECB 回應 | S1 的 `WR_BLOCK` 回應是 `0x89`，testbench 的 `parse_ecb_response()` 只認得 `WR_DWORD` / `RD_DWORD`，可能印出警告；不影響判斷 |
| SPI 介面 | testbench 把 `i_spi_sdio` 接 0，讀回資料為 0；S2 / S3 只看狀態 |
| 卡死後的狀態 | S2、S3、S4 在現在的 RTL 上會讓對應的控制器卡住，只能 reset。建議每個會卡死的測試獨立一次模擬，或放在最後 |
| S6 / S8 的 opcode | testbench 預設送 UC SEND。`rx_parser` 的 `bth_tx_opcode_match` 在 `ENABLE_ROCE_ACK = 1` 時接受 RC SEND 與 RC WRITE（[rx_parser.sv#L541](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L541)） |
| S11 的流量 | 真實 MAC 在 10G 板級不會背靠背送 60-byte frame；這裡是為了在模擬中重現讀出落後。Terasic S10 的 MAC 在 100G 下每 1.5 拍送一個，效果相同（DP-15） |
| S9 / S10 的 `i_sif_axis_tready` | 測試直接改 testbench 的這個變數；若同時跑 `monitor_sensor_egress()`（HOST2SEN 模式），它會在開始時把 ready 設成 1，要避免同時使用 |
| U2 的 RTS | `uart.sv` 只有在 `rts_n` 為 0 時接受 start bit，測試固定接 0 |

## 不適合定向模擬的項目

| 問題 | 原因 | 建議 |
|---|---|---|
| BR-1（Bridge 大封包） | 本 repo 沒有板級啟用 Bridge，testbench 也沒有 | 先在 `fpga_sensor_top_pkg.svh` 啟用 Bridge |
| PT-1 – PT-5（PTP） | 需要 PTP master 模型 | 寫一個送 Sync / Follow_Up / Delay_Resp 的行為模型 |
| TX-4（`roce_ack` checksum） | 觸發條件是不帶 payload 的 SEND 且 checksum ≤ 3，需刻意構造 IP header | 已用數值驗證確認；模擬時可用 IP identification 欄位調整 checksum |
| PE-5（I2C 速度） | 只是頻率換算 | 已在 [peripherals](../system/peripherals.md) 計算 |
