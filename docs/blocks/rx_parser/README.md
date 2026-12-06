# `rx_parser`

位置：[`HOLOLINK_top`](../README.md) › **`rx_parser`**（`rx_parser`）

## 功能綜觀

每個 host 埠一份，接收從 host（Ethernet MAC）來的封包，解析 header、分類後送到對應的處理路徑。

封包整包先存進緩衝，同時逐欄位解析 Ethernet / VLAN / IPv4 / UDP / RoCE BTH，檢查目的位址、IPv4 checksum 與 FCS。整包收完後依分類送往五個輸出之一：sensor TX（RoCE 寫入）、PTP、bridge、低速控制路徑（ECB、ARP、ping、BOOTP），或丟棄。`ENABLE_ROCE_ACK = 1` 時還會對 RoCE RC 封包回 ACK。

原始碼：[`fpga/nv_hsb_ip/rx_parser/rx_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)（866 行）。分類：封包資料路徑。

## 方塊圖

[![rx_parser block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | 本模組的 APB 暫存器。 |
| `axis_to_hdr` | [`axis_to_vec`](../lib/axis_to_vec.md) | 把封包開頭 `HDR_BYTES` byte 收集成一個 header 向量（`hdr`）… |
| `ipv4_buffer` | [`sc_fifo`](../lib/sc_fifo.md) | 每個封包一筆的 1 位元 FIFO：存 IPv4 header checksum 是否錯誤。 |
| `fcs_buffer` | [`sc_fifo`](../lib/sc_fifo.md) | 每個封包一筆的 2 位元 FIFO… |
| `hdr_buffer` | [`sc_fifo`](../lib/sc_fifo.md) | 每個封包一筆的 header 結果 FIFO：存解析出的分類旗標與欄位（`hdr_din`）。 |
| `u_roce_ack` | [`roce_ack`](roce_ack.md) | RoCE RC 的 ACK 產生器… |
| `u_axis_inp_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | 封包資料緩衝。 |
| `u_vlan_remove` | [`axis_remove`](../lib/axis_remove.md) | 從讀出的封包中移除 4 byte VLAN tag（位於 byte 12–15），只對帶 VLAN 的封包作用。 |
| `u_axis_out_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | 低速（控制平面）路徑的緩衝與寬度轉換：把要送往 `rx_ls_parser` 的封包從 `AXI_DWIDTH` 轉成 8 位元。 |
| `u_ls_axis_reg` | [`axis_reg`](../lib/axis_reg.md) | 低速輸出的暫存級，把資料、tlast、tuser、tkeep 一起打一拍後輸出到 `o_ls_axis_*`。 |
| 本層邏輯「欄位抽取・分類・IPv4 checksum」 | — | 從封包開頭（`axis_to_vec` 取前 58 byte）抽出 Ethernet、VLAN、IPv4、UDP、BTH 欄位… |
| 本層邏輯「讀出控制・分流」 | — | 讀出控制：metadata FIFO 有資料（`hdr_ready`）時讀一筆（`hdr_rden`）… |
| 本層邏輯「暫存器・統計」 | — | 只接狀態暫存器：`stat_reg` 的 `inst_dec_stat` 固定為 0… |

### `u_reg_map`（s_apb_reg）

本模組的 APB 暫存器。狀態字是各類封包的接收統計；控制字中的 RoCE ACK 設定（`cfg_ack_ctrl`）送給 `u_roce_ack`。

- 輸入來自：埠 `APB`（APB）；本層邏輯「暫存器・統計」（stat_reg）
- 輸出送往：`u_roce_ack`（cfg_ack_ctrl）
- 參數：`N_CTRL = inst_dec_nctrl`、`N_STAT = inst_dec_nstat`、`W_OFST = w_ofst`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L166-L172)

### `axis_to_hdr`（axis_to_vec）

把封包開頭 `HDR_BYTES` byte 收集成一個 header 向量（`hdr`），供 `u_roce_ack` 取出 BTH 等欄位產生 ACK。

- 輸入來自：埠 `i_axis_rx_*`（i_axis_rx_*）
- 輸出送往：`u_roce_ack`（bth_hdr_i 等 5 條）
- 參數：`DATA_WIDTH = HDR_BYTES*8`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L216-L219)

### `ipv4_buffer`（sc_fifo）

每個封包一筆的 1 位元 FIFO：存 IPv4 header checksum 是否錯誤。header 解析完成時寫入，輸出端讀出封包時（`hdr_rden`）同步讀出，作為丟包判斷之一。

- 輸入來自：本層邏輯「讀出控制・分流」（hdr_rden）；本層邏輯「欄位抽取・分類・IPv4 checksum」（parser_ipv4_chksum_iserr、proc_pipeline）
- 輸出送往：本層邏輯「讀出控制・分流」（ipv4_empty）；`u_vlan_remove`（buf_axis_tvalid）；`u_axis_out_buffer`（buf_rmv_axis_tvalid）
- 參數：`DATA_WIDTH = 1`、`FIFO_DEPTH = META_FIFO_DEPTH`
- 原始碼：[L381](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L381-L384)

### `fcs_buffer`（sc_fifo）

每個封包一筆的 2 位元 FIFO：在輸入封包最後一拍寫入 `{低速路徑快滿, FCS 錯誤}`，輸出端讀出封包時同步讀出，用來決定該封包是否丟棄。

- 輸入來自：`u_axis_out_buffer`（buf_rls_afull）；埠 `i_axis_rx_*`（i_axis_rx_*、＋fcs_err_data）；本層邏輯「讀出控制・分流」（hdr_rden）
- 輸出送往：本層邏輯「讀出控制・分流」（fcs_empty）；`u_vlan_remove`（buf_axis_tvalid）；`u_axis_out_buffer`（buf_rmv_axis_tvalid、ls_afull_iserr）
- 參數：`DATA_WIDTH = 2`、`FIFO_DEPTH = META_FIFO_DEPTH`
- 原始碼：[L401](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L401-L404)

### `hdr_buffer`（sc_fifo）

每個封包一筆的 header 結果 FIFO：存解析出的分類旗標與欄位（`hdr_din`）。輸出端以它的非空作為「有封包可讀」，讀出後決定這個封包送往哪個輸出。

- 輸入來自：本層邏輯「欄位抽取・分類・IPv4 checksum」（hdr_din、proc_pipeline）；本層邏輯「讀出控制・分流」（hdr_rden）
- 輸出送往：本層邏輯「讀出控制・分流」（hdr_empty）
- 參數：`DATA_WIDTH = AXI_HDR_WIDTH`、`FIFO_DEPTH = META_FIFO_DEPTH`
- 原始碼：[L567](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L567-L570)

### `u_roce_ack`（roce_ack）

RoCE RC 的 ACK 產生器：依收到封包的 BTH（QP、PSN、opcode）與 QP RAM 的狀態產生 ACK 封包，從 `o_ack_axis_*` 送往 `eth_pkt`。只在 `ENABLE_ROCE_ACK = 1` 時存在。

- 輸入來自：`u_reg_map`（cfg_ack_ctrl）；`axis_to_hdr`（bth_hdr_i 等 5 條）；埠 `APB`（APB）；本模組的輸入埠（i_stx_ready）；本層邏輯「讀出控制・分流」（ack_pkt_done 等 3 條）；本層邏輯「欄位抽取・分類・IPv4 checksum」（r_is_vlan_*、r_vlan_tci_*、＋is_stx）
- 輸出送往：本層邏輯「讀出控制・分流」（ack_empty）；`u_vlan_remove`（buf_axis_tvalid）；`u_axis_out_buffer`（buf_rmv_axis_tvalid）；埠 `o_ack_axis_*`（o_ack_axis_*）
- 參數：`W_DATA = AXI_DWIDTH`、`W_USER = USER_WIDTH`、`HDR_BYTES = 54`、`FIFO_DEPTH = INP_FIFO_DEPTH`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：if（ENABLE_ROCE_ACK）
- 原始碼：[L601](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L601-L608)

### `u_axis_inp_buffer`（axis_buffer）

封包資料緩衝。輸入封包整包存入（`WAIT2SEND = 1`，存完整個封包才可讀），讓 header 解析先完成；讀出時依 `hdr_buffer` 的分類送往 sensor TX、PTP、bridge 或低速路徑。輸入端沒有背壓（`NO_BACKPRESSURE = 1`）。

- 輸入來自：埠 `i_axis_rx_*`（i_axis_rx_*）
- 輸出送往：`u_vlan_remove`（buf_axis_*）；`u_axis_out_buffer`（buf_rmv_axis_*）；埠 `o_btx_axis_*`（o_btx_axis_*）；埠 `o_ptp_axis_*`（o_ptp_axis_*）；埠 `o_stx_axis_*`（o_stx_axis_*）
- 參數：`IN_DWIDTH = AXI_DWIDTH`、`OUT_DWIDTH = AXI_DWIDTH`、`WAIT2SEND = 1`、`BUF_DEPTH = INP_FIFO_DEPTH`、`OUTPUT_SKID = '0`、`NO_BACKPRESSURE = 1`
- 原始碼：[L672](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L672-L679)

### `u_vlan_remove`（axis_remove）

從讀出的封包中移除 4 byte VLAN tag（位於 byte 12–15），只對帶 VLAN 的封包作用。只在 `VLAN_DISABLE = 0` 時存在。

- 輸入來自：`u_roce_ack`（buf_axis_tvalid）；`u_axis_inp_buffer`（buf_axis_*）；`fcs_buffer`（buf_axis_tvalid）；`ipv4_buffer`（buf_axis_tvalid）
- 輸出送往：`u_axis_out_buffer`（buf_rmv_axis_*、is_ls_*）；埠 `o_btx_axis_*`（o_btx_axis_*）；埠 `o_ptp_axis_*`（o_ptp_axis_*）；埠 `o_stx_axis_*`（o_stx_axis_*）；本模組的輸出埠（o_dest_info）
- 參數：`W_USER = NUM_LS_INST+USER_WIDTH+3+72`、`REMOVE_OFFSET = 96`、`REMOVE_WIDTH = 32`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：else
- 原始碼：[L746](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L746-L751)

### `u_axis_out_buffer`（axis_buffer）

低速（控制平面）路徑的緩衝與寬度轉換：把要送往 `rx_ls_parser` 的封包從 `AXI_DWIDTH` 轉成 8 位元。只寫入分類為低速、且沒有被標記為「緩衝快滿」的封包；快滿旗標回送給 `fcs_buffer` 記錄。

- 輸入來自：`u_roce_ack`（buf_rmv_axis_tvalid）；`u_axis_inp_buffer`（buf_rmv_axis_*）；`u_vlan_remove`（buf_rmv_axis_*、is_ls_*）；`fcs_buffer`（buf_rmv_axis_tvalid、ls_afull_iserr）；`ipv4_buffer`（buf_rmv_axis_tvalid）
- 輸出送往：`fcs_buffer`（buf_rls_afull）；`u_ls_axis_reg`（rls_axis_*）
- 參數：`IN_DWIDTH = AXI_DWIDTH`、`OUT_DWIDTH = AXI_LS_DWIDTH`、`WAIT2SEND = 0`、`BUF_DEPTH = LS_FIFO_DEPTH`、`W_USER = 17 + NUM_LS_INST`、`OUTPUT_SKID = '1`、`ALMOST_FULL_DEPTH = RLS_AFULL_DEPTH`、`NO_BACKPRESSURE = 1`
- 原始碼：[L785](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L785-L794)

### `u_ls_axis_reg`（axis_reg）

低速輸出的暫存級，把資料、tlast、tuser、tkeep 一起打一拍後輸出到 `o_ls_axis_*`。

- 輸入來自：`u_axis_out_buffer`（rls_axis_*）
- 輸出送往：埠 `o_ls_axis_*`（o_ls_axis_*）
- 參數：`DWIDTH = AXI_LS_DWIDTH + (AXI_LS_DWIDTH/8) + NUM_LS_INST + 1 + USER_WIDTH`
- 原始碼：[L817](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L817-L819)

### 本層邏輯「欄位抽取・分類・IPv4 checksum」

從封包開頭（`axis_to_vec` 取前 58 byte）抽出 Ethernet、VLAN、IPv4、UDP、BTH 欄位，計算 IPv4 header checksum，把封包分類成 `is_stx`（感測器 TX）、`is_ls`（控制）、`is_ptp`、`is_btx`（bridge）等旗標，寫進 metadata FIFO。

- 輸入來自：本模組的輸入埠（i_dev_ip_addr、i_dev_mac_addr）
- 輸出送往：`u_roce_ack`（r_is_vlan_*、r_vlan_tci_*、＋is_stx）；`hdr_buffer`（hdr_din、proc_pipeline）；`ipv4_buffer`（parser_ipv4_chksum_iserr、proc_pipeline）；本模組的輸出埠（o_ptp_sync_msg）
- 詳細說明：[欄位抽取・分類・IPv4 checksum](rx_parser-cls.md)

### 本層邏輯「讀出控制・分流」

讀出控制：metadata FIFO 有資料（`hdr_ready`）時讀一筆（`hdr_rden`），依分類把資料 FIFO 的封包送往對應的出口（`rx_ls_parser`、PTP、`sensor_tx_pkt_proc`、bridge、`eth_pkt`）。

- 輸入來自：`u_roce_ack`（ack_empty）；`fcs_buffer`（fcs_empty）；`hdr_buffer`（hdr_empty）；`ipv4_buffer`（ipv4_empty）
- 輸出送往：`u_roce_ack`（ack_pkt_done 等 3 條）；`hdr_buffer`（hdr_rden）；`ipv4_buffer`（hdr_rden）；`fcs_buffer`（hdr_rden）；埠 `o_stx_axis_*`（o_stx_axis_*）
- 詳細說明：[讀出控制・分流](rx_parser-rd.md)

### 本層邏輯「暫存器・統計」

只接狀態暫存器：`stat_reg` 的 `inst_dec_stat` 固定為 0，`ipv4_chksum_err_cnt` 接到 IPv4 checksum 錯誤計數器 `parser_ipv4_chksum_err_cnt` 的低 32 bit，軟體可經 `u_reg_map` 讀到。rx_parser 主要的解析與分流邏輯在另外兩個六角形（欄位抽取・分類・IPv4 checksum，以及讀出控制・分流）。

- 輸出送往：`u_reg_map`（stat_reg）
- 詳細說明：[暫存器・統計](rx_parser-logic.md)

## 運作細節

| 項目 | 值 |
|---|---|
| 原始碼 | [`rx_parser/rx_parser.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv)（865 行）、[`rx_parser_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser_pkg.sv) |
| 實例 | [`HOLOLINK_top.sv#L383`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L383)（`gen_rx_parser`，每個 host 埠一份） |
| 時脈 | `host_clk`（= `i_hif_clk`）；暫存器在 `apb_clk` |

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

### 行為

#### Header 攤平

[`axis_to_vec`](../lib/axis_to_vec.md#axis_to_vec)（[L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L216)）把前 `HDR_BYTES` byte 收進暫存器，收滿（或封包提早結束）時 `hdr_valid` 脈衝一拍。`i_done` 綁 1，`o_axis_rx_tready` 沒接，所以它不會影響資料流。

64-bit 匯流排時，58 byte 需要 8 個 beat，`hdr_valid` 在第 8 個 beat 的下一拍出現。

#### 欄位抽取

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
| PTP messageType | 14[3:0] | 14[3:0]（沒有依 VLAN 位移） |

#### 分類

在 `hdr_valid` 那拍比對並暫存（[L493–L547](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L493-L547)），下一拍組合成旗標（[L555–L565](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L555-L565)）：

| 旗標 | 條件 |
|---|---|
| `is_ecb` | UDP ∧ IP 相符 ∧ MAC 相符 ∧ dport == `cfg_ecb_udp_port` |
| `is_roce_ecb` | UDP ∧ IP 相符 ∧ MAC 相符 ∧ dport == `cfg_stx_udp_port` ∧ dest QP == `cfg_roce_ecb_dest_qp` ∧ opcode 相符 |
| `is_stx` | 同上，但 dest QP **≠** `cfg_roce_ecb_dest_qp` |
| `is_bootp` | UDP ∧ MAC 相符 ∧ dport == 12268（不比對 IP） |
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

#### IPv4 checksum

[L325–L379](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L325-L379)：10 個 16-bit 字分 4 級相加（含進位回捲），第 5 級判斷結果是否為 `0xFFFF`。只有 EtherType == 0x0800 的封包會計算錯誤，錯誤時：

- `ipv4_chksum_err_cnt` + 1（飽和）。
- 結果寫入 `ipv4_buffer`，讀出時讓封包被丟棄。

#### Store-and-forward 與讀出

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

LS 封包另外在**進入** LS FIFO 時檢查空間：`fcs_buffer` 在封包 `tlast` 時記下 `buf_rls_afull`，讀出時若為 1，整個 LS 封包不寫入（[L799](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L799)）。

#### `tuser` 側帶格式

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

#### VLAN 移除

[`axis_remove`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L746-L769) 從 bit 96（byte 12）移除 32 bit，啟用條件 `buf_is_vlan && !buf_is_btx`。Bridge 封包保留 VLAN，其他輸出看到的都是**沒有 VLAN 的封包**。

### 時序

![rx_parser 讀出時序](../timing/rx_parser_readout.svg)

下圖是兩個背靠背的 10-beat 封包（HOST_WIDTH = 64）的讀出時序。重點：

- 64-bit 時 header 在第 8 拍（`D_CYCLES − 1`）收齊，`axis_to_vec` 的 `o_valid` 在下一拍，`proc_pipeline[0]` 再晚一拍寫入 `hdr_buffer`；10-beat 封包剛好與 `tlast` 同拍。
- IPv4 checksum 結果在 `proc_pipeline[4]`，比 `hdr_buffer` 晚 4 拍。
- metadata FIFO 的 `empty` 是暫存輸出（寫入後 2 拍才清除），再加 `hdr_ready` 暫存一拍，所以從 `tlast` 那一拍到第一個輸出 beat 是 **8 拍**。
- 連續讀出時每個封包之間只有 **1 拍**空檔：`buf_axis_eop` 的下一拍 `buf_axis_tready = 0`、同一拍 `hdr_rden = 1`，再下一拍 `buf_axis_tready` 重新拉高，而下一個封包的第一拍已經由 `fifo_rden` 預取好。n 拍的封包讀出需要 n + 1 拍。

### 不屬於 HSB 的流量

`rx_parser` 只認得 ARP、BOOTP、PTP、ECB（UDP 8192）、RoCEv2（UDP 4791）。其他封包（例如未知 EtherType 或未知 UDP 埠）的結果：

| dest MAC | 結果 |
|---|---|
| 本機 unicast | 所有分類旗標為 0 → 丟棄 |
| Broadcast / multicast | `is_btx = 1`；非 Bridge 模式下 `brx_axis_tready` 固定為 1 → 丟棄；Bridge 模式下交給 `bridge_pkt_proc` |

`HDR_BYTES = 58`（14 + 4 + 20 + 8 + 12）可容納 Ethernet + VLAN + IPv4 + UDP + BTH（不含 RETH），以及 1722B CoE header（46 byte，含 VLAN 50 byte）。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `VLAN_DISABLE`

| 值 | RTL 行為 |
|---|---|
| `0` | 以 byte 12–13 是否為 `0x8100` 判斷 VLAN（`is_vlan`），VLAN 時 Ethernet / IP 欄位全部往後取 4 byte；header 長度 `HDR_BYTES` 含 4 byte VLAN。buffer 之後的 `axis_remove`（`u_vlan_remove`，offset 96、寬 32 位元）在 `buf_is_vlan && !buf_is_btx` 時把 VLAN tag 從資料流中移除。 |
| `1` | `is_vlan = 0`、`vlan_tci = 0`，欄位固定從無 VLAN 的位置取；`HDR_BYTES` 不含 VLAN；沒有 `axis_remove`，buffer 輸出直接往下游。 |

`HOLOLINK_top` 傳入 `VLAN_DISABLE`：定義了 `DISABLE_VLAN` 時為 1，否則 0。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 以上條件都不成立（`else`） | `u_vlan_remove`（axis_remove） | [L745–L770](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L745-L770) |

只有宣告、assign 或 always 的分支：

- `VLAN_DISABLE`：[L242–L245](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L242-L245)、[L739–L745](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L739-L745)
- 以上條件都不成立（`else`）：[L245–L248](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L245-L248)

設定值：

- `VLAN_DISABLE` 預設 `0`
- `HOLOLINK_top` 的 `rx_parser` 傳入 `VLAN_DISABLE`

### `ENABLE_ROCE_ACK`

| 值 | RTL 行為 |
|---|---|
| `1` | 產生 `roce_ack`（QP RAM 掛在 `i_apb_m2s_qp_ram`）：對 RoCE RC write / send 產生 ACK 封包從 `o_ack_axis_*` 送出；`bth_tx_opcode_match` 同時接受 UC send 與 RC write / send。 |
| `0` | ACK 輸出全部為 0，QP RAM 的 APB 回應為 0；`bth_tx_opcode_match` 只接受 UC send。 |

`HOLOLINK_top` 只有在定義了 `SIF_TX_ROCE_RC_ENABLE` 時才傳入 `ENABLE_ROCE_ACK = 1`，否則使用預設 `0`。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `ENABLE_ROCE_ACK` | `u_roce_ack`（roce_ack） | [L600–L644](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L600-L644) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L645–L654](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L645-L654)

設定值：

- `ENABLE_ROCE_ACK` 預設 `0`

## 暫存器

[暫存器位址與欄位](rx_parser-regs.md)：`u_reg_map`，共 12 個暫存器。

## 參考

<details markdown="1"><summary>參數（9）</summary>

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

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`rx_parser`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L397) | `AXI_DWIDTH = `HOST_WIDTH`、`AXI_LS_DWIDTH = 8`、`MTU = `HOST_MTU`、`USER_WIDTH = VLAN_TUSER`、`VLAN_DISABLE = VLAN_DISABLE`、`NUM_LS_INST = NUM_LS_RX_INST` |

</details>

<details markdown="1"><summary>連線明細（43）</summary>

連到多個 instance、沒有畫出的訊號：`hdr_dout`（hdr_buffer → 6 個）。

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

<details markdown="1"><summary>埠（46）</summary>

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

被誰使用：[`HOLOLINK_top`](../README.md)（`rx_parser`）
