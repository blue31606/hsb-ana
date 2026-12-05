# `rx_parser`

位置：[`HOLOLINK_top`](../README.md) › **`rx_parser`**（`rx_parser`）

每個 host 埠一份。資料整包進 `u_axis_inp_buffer`（store-and-forward），同時 `axis_to_hdr` 抽出前 58 byte 做欄位抽取與分類，結果與 IPv4 checksum、FCS 分別排進 `hdr_buffer`、`ipv4_buffer`、`fcs_buffer`；三者都有資料時讀出控制放行一個封包，經 `u_vlan_remove` 剝 VLAN 後依分類送到 STX / PTP / LS / Bridge。

原始碼：[`fpga/nv_hsb_ip/rx_parser/rx_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)（866 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![rx_parser block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [欄位抽取・分類・IPv4 checksum](rx_parser-cls.md) | 從封包開頭（`axis_to_vec` 取前 58 byte）抽出 Ethernet、VLAN、IPv4、UDP、BTH 欄位… |
| [讀出控制・分流](rx_parser-rd.md) | 讀出控制：metadata FIFO 有資料（`hdr_ready`）時讀一筆（`hdr_rden`）… |
| [暫存器・統計](rx_parser-logic.md) | 只接狀態暫存器：`stat_reg` 的 `inst_dec_stat` 固定為 0… |
| [暫存器](rx_parser-regs.md) | `u_reg_map` 的位址與用途；總表 12 個暫存器 |

## 說明

每個 host 埠一份。接收 Ethernet MAC 的 AXIS 串流，解析 header、分類，整包收完後依分類送到 5 個輸出之一，不屬於任何分類的封包丟棄。

| 項目 | 值 |
|---|---|
| 原始碼 | [`rx_parser/rx_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)（865 行）、[`rx_parser_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser_pkg.sv) |
| 實例 | [`HOLOLINK_top.sv#L383`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L383)（`gen_rx_parser`，每個 host 埠一份） |
| 時脈 | `host_clk`（= `i_hif_clk`）；暫存器在 `apb_clk` |
| 分析深度 | 逐行 |

### 參數

| 參數 | 預設 | `HOLOLINK_top` 傳入 | 說明 |
|---|---|---|---|
| `AXI_DWIDTH` | 64 | `HOST_WIDTH` | |
| `AXI_LS_DWIDTH` | 8 | 8 | LS 輸出寬度 |
| `USER_WIDTH` | 17 | `VLAN_TUSER = 17` | `{is_vlan, vlan_tci[15:0]}` |
| `NUM_LS_INST` | 6 | 6 | LS 封包種類數 |
| `MTU` | 1500 | `HOST_MTU` | |
| `N_QP` | 1 | `SENSOR_TX_IF_INST` | 給 `roce_ack` |
| `ENABLE_ROCE_ACK` | 0 | 1 if `SIF_TX_ROCE_RC_ENABLE` | |
| `VLAN_DISABLE` | 0 | 1 if `DISABLE_VLAN` | |
| `SYNC_CLK` | 0 | `SYNC_CLK_HIF_APB` | |

內部常數（[L104–L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L104-L146)）：

| 常數 | 值 | 說明 |
|---|---|---|
| `HDR_BYTES` | 14 + 4 + 20 + 8 + 12 = **58** | 攤平的 header 長度（含 VLAN、BTH） |
| `BOOTP_UDP_PORT` | 12268 | |
| `LOOPBCK_UDP_PORT` | `16'h1000`（4096） | 常數，不是暫存器 |
| `PKT_DEPTH` | ⌈MTU / KEEP_WIDTH⌉ | 一個 MTU 的 beat 數 |
| `INP_FIFO_DEPTH` | 3 × `PKT_DEPTH`（≥256 bit）或 2 × `PKT_DEPTH` | 輸入 store-and-forward FIFO |
| `LS_FIFO_DEPTH` | 同上 | LS 輸出 FIFO |
| `RLS_AFULL_DEPTH` | 2 × 或 1 × `PKT_DEPTH` | LS FIFO almost full |
| `META_FIFO_DEPTH` | 31（`AXI_DWIDTH` ≥ 32） | 每筆一個封包的 metadata FIFO |

### 介面

| 方向 | 名稱 | 寬度 | 背壓 | 說明 |
|---|---|---|---|---|
| in | `i_axis_rx_*` | `AXI_DWIDTH` | 無 | 來自 MAC。`tuser` = FCS 錯誤 |
| out | `o_stx_axis_*` | `AXI_DWIDTH` | **無** | RoCE 資料 → `sensor_tx_pkt_proc`。`tuser` 固定 0 |
| out | `o_ptp_axis_*` | `AXI_DWIDTH` | **無** | → `ptp_top`。`tuser` = VLAN 資訊 |
| out | `o_ls_axis_*` | 8 | 有 | → `rx_ls_parser`。`tuser` = `{VLAN, LS 旗標[5:0]}` |
| out | `o_btx_axis_*` | `AXI_DWIDTH` | 有（輕微） | → `bridge_pkt_proc`。`tuser` = PTP message 類型 |
| out | `o_ack_axis_*` | `AXI_DWIDTH` | 有 | `roce_ack` 產生的 ACK/NAK → `eth_pkt` |
| out | `o_dest_info[71:0]` | 72 | | `{BTH dest QP[23:0], dest MAC[47:0]（byte 反轉）}`，與輸出資料同步 |
| out | `o_ptp_sync_msg` | 1 | | PTP Sync 進來的脈衝（Bridge 用） |
| in | `i_stx_ready[N_QP-1:0]` | | | 來自 `tx_stream_buffer.o_stx_is_ready` |
| in | `i_dev_mac_addr`、`i_dev_ip_addr` | 48、32 | | 本機位址 |
| APB | `i_apb_m2s` / `o_apb_s2m` | | | `inst_dec` 暫存器區 |
| APB | `i_apb_m2s_qp_ram` / `o_apb_s2m_qp_ram` | | | `roce_ack` 的 QP RAM |

### 內部結構

```mermaid
flowchart TB
  IN(["i_axis_rx_*"])
  A2V["axis_to_vec<br/>攤平前 58 byte"]
  DEC["欄位抽取（組合邏輯）<br/>固定 offset，依 VLAN 位移 4"]
  CLS["分類比對（1 拍）"]
  CK["IPv4 checksum<br/>5 級 pipeline"]
  ACK["roce_ack<br/>(ENABLE_ROCE_ACK)"]
  HF["hdr_buffer<br/>102 bit / 封包"]
  IF["ipv4_buffer<br/>1 bit / 封包"]
  FF["fcs_buffer<br/>{LS afull, FCS err} / 封包"]
  IB["u_axis_inp_buffer<br/>WAIT2SEND=1, NO_BACKPRESSURE=1"]
  RDY["讀出控制<br/>hdr_ready → hdr_rden → buf_axis_tready"]
  VR["axis_remove<br/>移除 VLAN"]
  LSB["u_axis_out_buffer<br/>→ 8 bit"]
  OUT{{"依 tuser 旗標分流"}}

  IN --> A2V --> DEC --> CLS --> HF
  DEC --> CK --> IF
  DEC --> ACK
  IN --> FF
  IN --> IB
  HF & IF & FF & ACK --> RDY
  IB --> RDY --> VR --> OUT
  OUT -- "is_ls" --> LSB --> LSO(["o_ls_axis_*"])
  OUT -- "is_stx" --> STX(["o_stx_axis_*"])
  OUT -- "is_ptp" --> PTP(["o_ptp_axis_*"])
  OUT -- "is_btx" --> BTX(["o_btx_axis_*"])
```

資料（`u_axis_inp_buffer`）與 metadata（三個 `sc_fifo`）分開排隊，讀出時一筆 metadata 對一個封包。

### 行為

#### 1. Header 攤平

[`axis_to_vec`](../lib/axis_to_vec.md#axis_to_vec)（[L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L216)）把前 `HDR_BYTES` byte 收進暫存器，收滿（或封包提早結束）時 `hdr_valid` 脈衝一拍。`i_done` 綁 1，`o_axis_rx_tready` 沒接，所以它不會影響資料流。

64-bit 匯流排時，58 byte 需要 8 個 beat，`hdr_valid` 在第 8 個 beat 的下一拍出現。

#### 2. 欄位抽取

[L242–L276](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L242-L276)，組合邏輯：

- `is_vlan = (byte[12:13] == 0x8100)`。是 VLAN 時，後面所有欄位 offset + 4。
- IPv4、UDP、BTH 都是固定 offset。**假設 IPv4 IHL = 5**（沒有 IP option）。
- ARP 的 TPA、ICMP type 與 UDP/BTH 欄位共用 byte，依封包種類解讀。

| 欄位 | 無 VLAN byte | 有 VLAN byte |
|---|---|---|
| dest MAC | 0–5 | 0–5 |
| src MAC | 6–11 | 6–11 |
| EtherType | 12–13 | 16–17 |
| IP protocol | 23 | 27 |
| IP dest | 30–33 | 34–37 |
| UDP dest port | 36–37 | 40–41 |
| UDP length | 38–39 | 42–43 |
| ARP TPA | 38–41 | 42–45 |
| ICMP type | 34 | 38 |
| BTH opcode | 42 | 46 |
| BTH dest QP | 47–49 | 51–53 |
| BTH PSN | 51–53 | 55–57 |
| PTP messageType | 14[3:0] | 14[3:0]（⚠️ 沒有依 VLAN 位移，見注意事項） |

#### 3. 分類

在 `hdr_valid` 那拍比對並暫存（[L493–L547](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L493-L547)），下一拍組合成旗標（[L555–L565](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L555-L565)）：

| 旗標 | 條件 |
|---|---|
| `is_ecb` | UDP ∧ IP 相符 ∧ MAC 相符 ∧ dport == `cfg_ecb_udp_port` |
| `is_roce_ecb` | UDP ∧ IP 相符 ∧ MAC 相符 ∧ dport == `cfg_stx_udp_port` ∧ dest QP == `cfg_roce_ecb_dest_qp` ∧ opcode 相符 |
| `is_stx` | 同上，但 dest QP **≠** `cfg_roce_ecb_dest_qp` |
| `is_bootp` | UDP ∧ MAC 相符 ∧ dport == 12268（不比對 IP；推測是因為開機時 IP 可能還沒決定） |
| `is_loopbk` | UDP ∧ IP 相符 ∧ MAC 相符 ∧ dport == 4096 |
| `is_ping` | protocol == ICMP ∧ type == 8 ∧ IP 相符 ∧ MAC 相符 |
| `is_arp` | (廣播 ∨ MAC 相符) ∧ EtherType == 0x0806 ∧ TPA == 本機 IP |
| `is_ptp` | EtherType == 0x88F7 ∧ dest MAC ∈ {`01:1B:19:00:00:00`, `01:80:C2:00:00:0E`} |
| `is_btx` | ¬MAC 相符 ∧ ¬`is_arp` |

opcode 相符（[L541](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L541)）：

```systemverilog
bth_tx_opcode_match <= (opcode_is_uc && opcode_is_send)
                    || (opcode_is_rc && (opcode_is_write || opcode_is_send) && ENABLE_ROCE_ACK);
```

**所有旗標都是 0 的封包會被丟棄。** 讀出時 `buf_axis_tvalid` 正常，但沒有任何輸出的 `tvalid` 會拉高。

#### 4. IPv4 checksum

[L325–L379](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L325-L379)：10 個 16-bit 字分 4 級相加（含進位回捲），第 5 級判斷結果是否為 `0xFFFF`。只有 EtherType == 0x0800 的封包會計算錯誤，錯誤時：

- `ipv4_chksum_err_cnt` + 1（飽和）。
- 結果寫入 `ipv4_buffer`，讀出時讓封包被丟棄。

#### 5. Store-and-forward 與讀出

`u_axis_inp_buffer`（[L672–L700](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L672-L700)）是 [`axis_buffer`](../lib/axis_buffer.md#axis_buffer)，`WAIT2SEND = 1`（整包收完才放行）、`NO_BACKPRESSURE = 1`（永遠接收）。

讀出控制（[L712–L737](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L712-L737)）：

```systemverilog
hdr_ready <= (!ipv4_empty && !fcs_empty && !hdr_empty && !hdr_rden && !ack_empty);
if (buf_axis_tready) buf_axis_tready <= !buf_axis_eop;   // 送到 tlast 為止
else                 buf_axis_tready <= hdr_ready;
assign hdr_rden   = hdr_ready && !buf_axis_tready;      // 每個封包讀一次 metadata
assign ipv4_invld = ipv4_iserr | fcs_iserr | ack_is_err;
assign buf_axis_tvalid = ipv4_invld ? '0 : w_buf_axis_tvalid && buf_axis_tready;
```

- 三個 metadata FIFO 都有資料，代表封包已經收完（`fcs_buffer` 在 `tlast` 寫入）且 checksum 已經算完。
- 有錯（IPv4 checksum、FCS、`roce_ack` 判定）的封包照樣從 FIFO 讀出，但 `tvalid` 被遮成 0，等於丟棄。
- `w_buf_axis_tready = buf_axis_tready && (i_btx_axis_tready || !buf_is_btx)`：只有 Bridge 封包會受下游背壓。

LS 封包另外在**進入** LS FIFO 時檢查空間：`fcs_buffer` 在封包 `tlast` 時記下 `buf_rls_afull`，讀出時若為 1，整個 LS 封包不寫入（[L799](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L799)）。這避免半個封包進入 8-bit 的 LS 路徑。

#### 6. `tuser` 側帶格式

`hdr_din`（[L588](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L588)，102 bit）讀出後重排成 `buf_axis_tuser`（[L733](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L733)），跟著資料走：

| Bit | 欄位 | 用途 |
|---|---|---|
| [0] | `is_loopbk` | LS index 0 |
| [1] | `is_bootp` | LS index 1 |
| [2] | `is_ecb` | LS index 2 |
| [3] | `is_ping` | LS index 3 |
| [4] | `is_arp` | LS index 4 |
| [5] | `is_roce_ecb` | LS index 5 |
| [21:6] | VLAN TCI | |
| [22] | `is_vlan` | |
| [23] | `is_stx` | `o_stx_axis_tvalid` |
| [24] | `is_btx` | `o_btx_axis_tvalid` |
| [25] | `is_ptp` | `o_ptp_axis_tvalid` |
| [73:26] | dest MAC（byte 反轉） | `o_dest_info[47:0]` |
| [97:74] | BTH dest QP | `o_dest_info[71:48]` |

`is_ls = |tuser[5:0]`（[L830](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L830)）。PTP messageType（`hdr_dout[84:81]`）不放進 `tuser`，直接編碼成 `o_btx_axis_tuser`：Sync = 1、Follow_Up = 2、Delay_Resp = 3。

#### 7. VLAN 移除

[`axis_remove`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L746-L769) 從 bit 96（byte 12）移除 32 bit，啟用條件 `buf_is_vlan && !buf_is_btx`。Bridge 封包保留 VLAN，其他輸出看到的都是**沒有 VLAN 的封包**。

### 時序

![rx_parser 讀出時序](../timing/rx_parser_readout.svg)

這張圖由逐拍模型產生（`--wave`），內容是兩個背靠背的 10-beat 封包（HOST_WIDTH = 64）；未經 HDL 模擬。重點：

- 64-bit 時 header 在第 8 拍（`D_CYCLES − 1`）收齊，`axis_to_vec` 的 `o_valid` 在下一拍，`proc_pipeline[0]` 再晚一拍寫入 `hdr_buffer`；10-beat 封包剛好與 `tlast` 同拍。
- IPv4 checksum 結果在 `proc_pipeline[4]`，比 `hdr_buffer` 晚 4 拍。
- metadata FIFO 的 `empty` 是暫存輸出（寫入後 2 拍才清除），再加 `hdr_ready` 暫存一拍，所以從 `tlast` 那一拍到第一個輸出 beat 是 **8 拍**。
- 連續讀出時每個封包之間只有 **1 拍**空檔：`buf_axis_eop` 的下一拍 `buf_axis_tready = 0`、同一拍 `hdr_rden = 1`，再下一拍 `buf_axis_tready` 重新拉高，而下一個封包的第一拍已經由 `fifo_rden` 預取好。n 拍的封包讀出需要 n + 1 拍（以逐拍模型確認）。各板級能否跟上線速見 [performance §7](../system/performance.md#7-rx_parser-讀出能力逐拍模型)。（S10 在 100G 下的後果見 [DP-15](../system/issues.md)）

### 暫存器

`inst_dec` 區，基底 `0x0200_0000 + host × 0x1_0000`（[all-registers.md](../system/registers.md#區塊總覽)）。

| Offset | 名稱 | Reset | 說明 |
|---|---|---|---|
| 0x00 | `inst_dec_scratch` | 0 | |
| 0x04 | `inst_dec_ctrl` | 0 | bit 8：清除 `ipv4_chksum_err_cnt`（見注意事項 1） |
| 0x08 | `lpbk_udp_port` | 0 | 會讀出成 `cfg_lpbk_udp_port`，但**沒有被使用** |
| 0x0C | `roce_ecb_dest_qp` | `0x1000` | |
| 0x10、0x14 | `inst_dec_rsvd_1/2` | 0 | 未使用 |
| 0x18 | `static_hif_qp` | 0 | 未使用（RTL 與 host 軟體都沒有引用） |
| 0x1C | `inst_dec_ack_ctrl` | 0 | 給 `roce_ack`（[roce_ack.md](../rx_parser/roce_ack.md#暫存器)） |
| 0x20 | `ecb_udp_port` | `0x2000`（8192） | |
| 0x24 | `stx_udp_port` | `0x12B7`（4791） | |
| 0x84 | `ipv4_chksum_err_cnt` | — | RO |

Reset 值來自 [`RST_VAL`（L164）](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L164)；`s_apb_reg` 用 `RST_VAL[j*32 +: 32]` 初始化第 `j` 個暫存器。

### 不屬於 HSB 的流量

`rx_parser` 只認得 ARP、BOOTP、PTP、ECB（UDP 8192）、RoCEv2（UDP 4791）。其他封包（例如未知 EtherType 或未知 UDP 埠）的結果：

| dest MAC | 結果 |
|---|---|
| 本機 unicast | 所有分類旗標為 0 → 丟棄 |
| Broadcast / multicast | `is_btx = 1`；非 Bridge 模式下 `brx_axis_tready` 固定為 1 → 丟棄；Bridge 模式下交給 `bridge_pkt_proc` |

`HDR_BYTES = 58`（14 + 4 + 20 + 8 + 12）可容納 Ethernet + VLAN + IPv4 + UDP + BTH（不含 RETH），以及 1722B CoE header（46 byte，含 VLAN 50 byte）。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `AXI_LS_DWIDTH` | `8` |  |
| `USER_WIDTH` | `17` |  |
| `NUM_LS_INST` | `6` |  |
| `MTU` | `1500` | Maximum packet size in bytes |
| `N_QP` | `1` |  |
| `ENABLE_ROCE_ACK` | `0` |  |
| `VLAN_DISABLE` | `0` |  |
| `SYNC_CLK` | `0` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`rx_parser`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L397) | `AXI_DWIDTH = `HOST_WIDTH`、`AXI_LS_DWIDTH = 8`、`MTU = `HOST_MTU`、`USER_WIDTH = VLAN_TUSER`、`VLAN_DISABLE = VLAN_DISABLE`、`NUM_LS_INST = NUM_LS_RX_INST` |

## 注意事項

1. **計數清除位元借用了別區的常數。** `inst_dec_stat_rst = ctrl_reg[eth_pkt_ctrl][8]`（[L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L193)）。`eth_pkt_ctrl` 是 `eth_pkt` 區的 index（= 1），所以實際是 `inst_dec_ctrl` bit 8。功能正確，但寫法容易誤讀。（[NT-3](../system/issues.md)）
2. **`lpbk_udp_port` 暫存器沒有作用。** 分類用的是常數 `LOOPBCK_UDP_PORT`。（[NT-3](../system/issues.md)）
3. **PTP messageType 沒有依 VLAN 位移。** `rx_msg_type_ptp_hdr <= hdr_array[14][3:0]`（[L536](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L536)）。帶 VLAN 的 PTP 封包，byte 14 是 VLAN TCI 的高位，不是 messageType。影響 `o_ptp_sync_msg` 與 Bridge 的 PTP 類型編碼。`ptp_top` 自己會再解析封包，不受影響（推斷）。（[DP-3](../system/issues.md)）
4. **分類沒有直接檢查 EtherType == 0x0800。** IP 類封包靠 protocol 欄位 + MAC + IP 比對。非 IP 封包剛好在這些 byte 出現相符的值時會誤判，但機率極低。（[DP-4](../system/issues.md)）
5. **輸入 FIFO 溢位後，資料與 metadata 永久錯開，直到 reset。** `NO_BACKPRESSURE = 1` 時 `gbx_axis_tready` 恆為 1，`sc_fifo` 滿了直接丟 beat（`wr_en = wr & ~full`，[sc_fifo.sv#L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L109)）。但 `axis_buffer` 的封包計數 `in_pkt_cnt` 加的是 `fifo_wren && tlast`，而 `fifo_wren = gbx_axis_tvalid && gbx_axis_tready` 沒有看 `full`（[axis_buffer.sv#L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L213)、[#L266](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L266)）。所以被丟掉的 `tlast` 仍然被算成「一個完整封包」：（[DP-1](../system/issues.md)）
   - 資料 FIFO 裡少了一個 `tlast`，讀出時被截斷的封包和下一個封包接成一包；metadata FIFO 卻每個輸入封包各一筆。之後每一包都配到**前一包**的 metadata（分類、dest MAC、QP 都錯）。
   - `in_pkt_cnt` 永遠比實際多 1，`WAIT2SEND` 的保證失效：讀出會在封包還沒收完時就開始，輸出中間出現 `tvalid` 空拍。
   - 這兩個狀態不會自行恢復，只有 reset 能清掉。

   逐拍模型重現了這個過程：Bridge 模式下讀出被擋 2000 拍，輸入 FIFO 丟掉 1129 個 beat；之後送入的 63 個封包**全部**配錯 metadata（R + M，[performance §7](../system/performance.md#7-rx_parser-讀出能力逐拍模型)）。讀出被擋只有兩種來源：Bridge 背壓（只擋 `is_btx` 封包），以及 512-bit / 201.42 MHz 的 Terasic S10 在 100G 下連續收到短封包（讀出每包多 1 拍，見[上面的時序](../rx_parser/README.md#時序)）。10G 板級與 PYNQ 的讀出在任何封包長度下都跟得上線速。
6. **Metadata FIFO 比資料 FIFO 先滿，而且三個 metadata FIFO 各自丟。** `META_FIFO_DEPTH = 31`（實際 32），64-bit / MTU 4096 時資料 FIFO 可容納 128 個最小封包，512-bit 時 256 個。`hdr_buffer`、`ipv4_buffer`、`fcs_buffer` 的寫入時間點不同（header 完成、IPv4 pipeline 結束、`tlast`），也都沒有看 `full`，所以溢位時三者丟掉的不是同一筆，彼此也會錯開。模型中 S10 收 60-byte 線速封包時三者分別丟 1222 / 1220 / 1223 筆（R + M）。觸發條件與第 5 項相同：只有讀出落後時才會發生。（[DP-2](../system/issues.md)）

### DP-1

**中**｜輸入 FIFO 滿時丟 beat，但 `in_pkt_cnt` 照樣計入被丟的 `tlast`；之後每個封包都配到前一包的 metadata、`WAIT2SEND` 失效，**直到 reset**

- 觸發條件：讀出停滯讓輸入 FIFO 填滿：Bridge 背壓，或 Terasic S10 在 100G 下連續收到短封包（DP-15）
- 確認方法：R + M
- 建議修正：改成整包丟棄：在 SOF 檢查剩餘空間 ≥ MTU，不夠就丟整包並計數；`in_pkt_cnt` 只計實際寫入的 `tlast`
- 定向測試 S11 `dt_rx_parser_burst`（系統）：激勵：400 個 60-byte frame 背靠背（中間沒有空拍）送往其他 MAC；之後讀 3 次 `glb_scratch`；判斷：流量停止後 `in_pkt_cnt == out_pkt_cnt`，3 次 ECB 讀取都正確；在 `41cecaa` 上預期：計數不相等、ECB 讀取逾時或讀錯，失敗；之後到 reset 前都錯

### DP-2

**中**｜metadata FIFO（32 筆）比資料 FIFO（128–256 個最小封包）先滿；三個 metadata FIFO 寫入時間不同、各自丟，彼此錯開

- 觸發條件：讀出落後於輸入（同 DP-1）；10G 板級與 PYNQ 不會發生
- 確認方法：R + M
- 建議修正：加深 metadata FIFO 到與資料 FIFO 的最小封包數相同，或在任一 metadata FIFO almost full 時整包丟棄
- 定向測試 S11 `dt_rx_parser_burst`（系統）：激勵：400 個 60-byte frame 背靠背（中間沒有空拍）送往其他 MAC；之後讀 3 次 `glb_scratch`；判斷：流量停止後 `in_pkt_cnt == out_pkt_cnt`，3 次 ECB 讀取都正確；在 `41cecaa` 上預期：計數不相等、ECB 讀取逾時或讀錯，失敗；之後到 reset 前都錯

### DP-3

**中**｜帶 VLAN 的 PTP 封包從 byte 14 讀 messageType（那是 VLAN TCI）

- 觸發條件：網路上的 PTP 帶 802.1Q tag
- 確認方法：R
- 建議修正：見修正草稿 F-4（見下方）
- 定向測試 S5 `dt_vlan_ptp_type`（系統）：激勵：不帶與帶 VLAN（TCI `0x6005`）的 Follow_Up；判斷：`is_ptp_sync_msg` 不產生脈衝；在 `41cecaa` 上預期：帶 VLAN 時被當成 Sync，失敗

#### 修正草稿 F-4：rx_parser VLAN PTP messageType

[rx_parser.sv#L536](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L536)：依 `is_vlan` 位移 4 byte。

```diff
-      rx_msg_type_ptp_hdr    <= hdr_array[14][3:0];
+      rx_msg_type_ptp_hdr    <= is_vlan ? hdr_array[18][3:0] : hdr_array[14][3:0];
```

同一段的 `eth_type_ptp` 已經用 VLAN 位移後的 `eth_hdr_i.ethertype`（[L252](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L252)），不需要改；`VLAN_DISABLE` 時 `is_vlan = 0`，這行改動也不影響。

### DP-4

**低**｜分類不檢查 EtherType == 0x0800

- 觸發條件：非 IP 封包剛好在 protocol / IP 位置出現相符的值
- 確認方法：R
- 建議修正：在 IP 類條件中加 `ethertype == 0x0800`（VLAN 時看內層）

### DP-15

**中（S10）**｜n 拍封包讀出需要 n + 1 拍；512-bit / 201.42 MHz 時連續短封包的讀出比 100G 線速慢，輸入緩衝逐漸填滿，接著觸發 DP-1、DP-2

- 觸發條件：Terasic S10，100G 連續收到 2 KB 以下的封包：60 byte 約 108 個、1500 byte 約 720 個之後溢位
- 確認方法：R + M
- 建議修正：讀出改成背靠背（`eop` 同拍讀下一筆 metadata），或提高 HIF 時脈

### NT-3

**註**｜`inst_dec_stat_rst` 借用 `eth_pkt_ctrl` 常數；`lpbk_udp_port` 暫存器沒有作用

## Instance

連到多個 instance、沒有畫出的訊號：`hdr_dout`（hdr_buffer → 6 個）。

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) |  | [L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L166-L172) |
| `axis_to_hdr` | [`axis_to_vec`](../lib/axis_to_vec.md) |  | [L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L216-L219) |
| `ipv4_buffer` | [`sc_fifo`](../lib/sc_fifo.md) |  | [L381](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L381-L384) |
| `fcs_buffer` | [`sc_fifo`](../lib/sc_fifo.md) |  | [L401](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L401-L404) |
| `hdr_buffer` | [`sc_fifo`](../lib/sc_fifo.md) |  | [L567](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L567-L570) |
| `u_roce_ack` | [`roce_ack`](roce_ack.md) | if（ENABLE_ROCE_ACK） | [L601](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L601-L608) |
| `u_axis_inp_buffer` | [`axis_buffer`](../lib/axis_buffer.md) |  | [L672](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L672-L679) |
| `u_vlan_remove` | [`axis_remove`](../lib/axis_remove.md) | else | [L746](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L746-L751) |
| `u_axis_out_buffer` | [`axis_buffer`](../lib/axis_buffer.md) |  | [L785](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L785-L794) |
| `u_ls_axis_reg` | [`axis_reg`](../lib/axis_reg.md) |  | [L817](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L817-L819) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_roce_ack` | `讀出控制・分流` | ack_empty | `ack_empty` |
| `u_roce_ack` | `u_vlan_remove` | buf_axis_tvalid | `buf_axis_tvalid` |
| `u_roce_ack` | `u_axis_out_buffer` | buf_rmv_axis_tvalid | `buf_rmv_axis_tvalid` |
| `u_axis_inp_buffer` | `u_vlan_remove` | buf_axis_* | `buf_axis_tdata`、`buf_axis_tkeep`、`buf_axis_tlast`、`buf_axis_tvalid` |
| `u_axis_inp_buffer` | `u_axis_out_buffer` | buf_rmv_axis_* | `buf_rmv_axis_tdata`、`buf_rmv_axis_tkeep`、`buf_rmv_axis_tlast`、`buf_rmv_axis_tvalid` |
| `u_axis_inp_buffer` | `o_btx_axis_*（輸出）` | o_btx_axis_* | `o_btx_axis_tdata`、`o_btx_axis_tkeep`、`o_btx_axis_tlast`、`o_btx_axis_tvalid` |
| `u_axis_inp_buffer` | `o_ptp_axis_*（輸出）` | o_ptp_axis_* | `o_ptp_axis_tdata`、`o_ptp_axis_tkeep`、`o_ptp_axis_tlast`、`o_ptp_axis_tvalid` |
| `u_axis_inp_buffer` | `o_stx_axis_*（輸出）` | o_stx_axis_* | `o_stx_axis_tdata`、`o_stx_axis_tkeep`、`o_stx_axis_tlast`、`o_stx_axis_tvalid` |
| `u_axis_out_buffer` | `fcs_buffer` | buf_rls_afull | `buf_rls_afull` |
| `u_vlan_remove` | `u_axis_out_buffer` | buf_rmv_axis_*、is_ls_* | `buf_rmv_axis_tdata`、`buf_rmv_axis_tkeep`、`buf_rmv_axis_tlast`、`buf_rmv_axis_tuser`、`buf_rmv_axis_tvalid`、`is_ls` |
| `u_vlan_remove` | `o_btx_axis_*（輸出）` | o_btx_axis_* | `o_btx_axis_tdata`、`o_btx_axis_tkeep`、`o_btx_axis_tlast`、`o_btx_axis_tuser`、`o_btx_axis_tvalid` |
| `u_vlan_remove` | `o_ptp_axis_*（輸出）` | o_ptp_axis_* | `o_ptp_axis_tdata`、`o_ptp_axis_tkeep`、`o_ptp_axis_tlast`、`o_ptp_axis_tuser`、`o_ptp_axis_tvalid` |
| `u_vlan_remove` | `o_stx_axis_*（輸出）` | o_stx_axis_* | `o_stx_axis_tdata`、`o_stx_axis_tkeep`、`o_stx_axis_tlast`、`o_stx_axis_tvalid` |
| `u_vlan_remove` | `其他（輸出）` | o_dest_info | `o_dest_info` |
| `u_reg_map` | `u_roce_ack` | cfg_ack_ctrl | `cfg_ack_ctrl` |
| `fcs_buffer` | `讀出控制・分流` | fcs_empty | `fcs_empty` |
| `fcs_buffer` | `u_vlan_remove` | buf_axis_tvalid | `buf_axis_tvalid` |
| `fcs_buffer` | `u_axis_out_buffer` | buf_rmv_axis_tvalid、ls_afull_iserr | `buf_rmv_axis_tvalid`、`ls_afull_iserr` |
| `axis_to_hdr` | `u_roce_ack` | bth_hdr_i 等 5 條 | `bth_hdr_i`、`eth_hdr_i`、`hdr_valid`、`ip_hdr_i`、`udp_hdr_i` |
| `hdr_buffer` | `讀出控制・分流` | hdr_empty | `hdr_empty` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `APB（輸入）` | `u_roce_ack` | APB | `i_apb_m2s_qp_ram` |
| `i_axis_rx_*（輸入）` | `axis_to_hdr` | i_axis_rx_* | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `i_axis_rx_*（輸入）` | `u_axis_inp_buffer` | i_axis_rx_* | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| `i_axis_rx_*（輸入）` | `fcs_buffer` | i_axis_rx_*<br/>＋fcs_err_data | `fcs_err_data`、`i_axis_rx_tlast`、`i_axis_rx_tvalid` |
| `其他（輸入）` | `欄位抽取・分類・IPv4 checksum` | i_dev_ip_addr、i_dev_mac_addr | `i_dev_ip_addr`、`i_dev_mac_addr` |
| `其他（輸入）` | `u_roce_ack` | i_stx_ready | `i_stx_ready` |
| `ipv4_buffer` | `讀出控制・分流` | ipv4_empty | `ipv4_empty` |
| `ipv4_buffer` | `u_vlan_remove` | buf_axis_tvalid | `buf_axis_tvalid` |
| `ipv4_buffer` | `u_axis_out_buffer` | buf_rmv_axis_tvalid | `buf_rmv_axis_tvalid` |
| `u_roce_ack` | `o_ack_axis_*（輸出）` | o_ack_axis_* | `o_ack_axis_tdata`、`o_ack_axis_tkeep`、`o_ack_axis_tlast`、`o_ack_axis_tuser`、`o_ack_axis_tvalid` |
| `u_ls_axis_reg` | `o_ls_axis_*（輸出）` | o_ls_axis_* | `o_ls_axis_tdata`、`o_ls_axis_tkeep`、`o_ls_axis_tlast`、`o_ls_axis_tuser`、`o_ls_axis_tvalid` |
| `u_axis_out_buffer` | `u_ls_axis_reg` | rls_axis_* | `rls_axis_tdata`、`rls_axis_tkeep`、`rls_axis_tlast`、`rls_axis_tuser`、`rls_axis_tvalid` |
| `讀出控制・分流` | `u_roce_ack` | ack_pkt_done 等 3 條 | `ack_pkt_done`、`ack_pkt_is_err`、`hdr_rden` |
| `欄位抽取・分類・IPv4 checksum` | `u_roce_ack` | r_is_vlan_*、r_vlan_tci_*<br/>＋is_stx | `is_stx`、`r_is_vlan`、`r_vlan_tci` |
| `欄位抽取・分類・IPv4 checksum` | `hdr_buffer` | hdr_din、proc_pipeline | `hdr_din`、`proc_pipeline` |
| `讀出控制・分流` | `hdr_buffer` | hdr_rden | `hdr_rden` |
| `讀出控制・分流` | `ipv4_buffer` | hdr_rden | `hdr_rden` |
| `欄位抽取・分類・IPv4 checksum` | `ipv4_buffer` | parser_ipv4_chksum_iserr、proc_pipeline | `parser_ipv4_chksum_iserr`、`proc_pipeline` |
| `讀出控制・分流` | `fcs_buffer` | hdr_rden | `hdr_rden` |
| `欄位抽取・分類・IPv4 checksum` | `其他（輸出）` | o_ptp_sync_msg | `o_ptp_sync_msg` |
| `讀出控制・分流` | `o_stx_axis_*（輸出）` | o_stx_axis_* | `o_stx_axis_tuser` |
| `暫存器・統計` | `u_reg_map` | stat_reg | `stat_reg` |

</details>

## 埠

<details><summary>46 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `host_clk` | 輸入 | 1 |
| `host_rst` | 輸入 | 1 |
| `apb_clk` | 輸入 | 1 |
| `apb_rst` | 輸入 | 1 |
| `i_dev_mac_addr` | 輸入 | `[47:0]` |
| `i_dev_ip_addr` | 輸入 | `[31:0]` |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_apb_m2s_qp_ram` | 輸入 | `apb_m2s` |
| `o_apb_s2m_qp_ram` | 輸出 | `apb_s2m` |
| `o_dest_info` | 輸出 | `[71:0]` |
| `o_ptp_sync_msg` | 輸出 | 1 |
| `i_stx_ready` | 輸入 | `[N_QP-1:0]` |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | 1 |
| `i_axis_rx_tkeep` | 輸入 | `[KEEP_WIDTH-1:0]` |
| `o_stx_axis_tvalid` | 輸出 | 1 |
| `o_stx_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_stx_axis_tlast` | 輸出 | 1 |
| `o_stx_axis_tuser` | 輸出 | 1 |
| `o_stx_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `o_ptp_axis_tvalid` | 輸出 | 1 |
| `o_ptp_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_ptp_axis_tlast` | 輸出 | 1 |
| `o_ptp_axis_tuser` | 輸出 | `[USER_WIDTH-1:0]` |
| `o_ptp_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `o_ls_axis_tvalid` | 輸出 | 1 |
| `o_ls_axis_tdata` | 輸出 | `[AXI_LS_DWIDTH-1:0]` |
| `o_ls_axis_tlast` | 輸出 | 1 |
| `o_ls_axis_tuser` | 輸出 | `[USER_WIDTH+NUM_LS_INST-1:0]` |
| `o_ls_axis_tkeep` | 輸出 | `[KEEP_LS_WIDTH-1:0]` |
| `i_ls_axis_tready` | 輸入 | 1 |
| `o_btx_axis_tvalid` | 輸出 | 1 |
| `o_btx_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_btx_axis_tlast` | 輸出 | 1 |
| `o_btx_axis_tuser` | 輸出 | `[1:0]` |
| `o_btx_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `i_btx_axis_tready` | 輸入 | 1 |
| `o_ack_axis_tvalid` | 輸出 | 1 |
| `o_ack_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_ack_axis_tlast` | 輸出 | 1 |
| `o_ack_axis_tuser` | 輸出 | `[USER_WIDTH-1:0]` |
| `o_ack_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `i_ack_axis_tready` | 輸入 | 1 |

</details>

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`rx_parser`
