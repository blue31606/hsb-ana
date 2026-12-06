# `roce_ack`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](README.md) › **`roce_ack`**（`u_roce_ack`）

## 功能綜觀

RoCE RC 接收端的 ACK / NAK 產生器，位於 `rx_parser` 內（`ENABLE_ROCE_ACK = 1` 時存在）。依收到封包的 BTH（QP、PSN、opcode）與 QP RAM 中的期望 PSN 判斷是否正確，產生 ACK 或 NAK 封包並附加 ICRC。

原始碼：[`fpga/nv_hsb_ip/roce/roce_ack.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv)（644 行）。分類：封包資料路徑。

## 方塊圖

[![roce_ack block view](roce_ack.svg)](roce_ack.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `err_fifo` | [`sc_fifo`](../lib/sc_fifo.md) | 每個封包一筆：記錄 PSN / QP 檢查是否錯誤，供 `rx_parser` 決定是否丟棄該封包。 |
| `roce_ack_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) | 把 ACK 封包的內容（header 欄位與 AETH）從向量轉成 AXIS 拍。 |
| `u_host_qp_ram` | [`s_apb_ram`](../lib/s_apb_ram.md) | host QP RAM（APB 可讀寫）：每個 QP 的對方位址、期望 PSN 等，產生 ACK 時讀出。 |
| `u_roce_icrc` | [`roce_icrc`](../lib/roce_icrc.md) | 計算 ACK 封包的 ICRC 並附加在尾端。 |
| `u_axis_out_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | ACK 封包的輸出緩衝，輸出到 `o_axis_*`。 |
| 本層邏輯「本層邏輯」 | — | RoCE RC（可靠連線）接收端的 ACK / NAK 產生。 |

### `err_fifo`（sc_fifo）

每個封包一筆：記錄 PSN / QP 檢查是否錯誤，供 `rx_parser` 決定是否丟棄該封包。

- 輸入來自：本模組的輸入埠（i_rd_en）；本層邏輯「本層邏輯」（pkt_err、pkt_err_wr）
- 輸出送往：本模組的輸出埠（o_empty、o_is_err）
- 參數：`DATA_WIDTH = 1`、`FIFO_DEPTH = META_FIFO_DEPTH`、`MEM_STYLE = "LUT"`
- 原始碼：[L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L411-L415)

### `roce_ack_to_axis`（vec_to_axis）

把 ACK 封包的內容（header 欄位與 AETH）從向量轉成 AXIS 拍。

- 輸入來自：`u_host_qp_ram`（resp_data_be）；本模組的輸入埠（resp_valid）；本層邏輯「本層邏輯」（vlan_tuser_r_*）
- 輸出送往：本層邏輯「本層邏輯」（resp_busy）；`u_roce_icrc`（resp_*）
- 參數：`AXI_DWIDTH = W_DATA`、`DATA_WIDTH = RESP_BYTES*8`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L452](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L452-L456)

### `u_host_qp_ram`（s_apb_ram）

host QP RAM（APB 可讀寫）：每個 QP 的對方位址、期望 PSN 等，產生 ACK 時讀出。

- 輸入來自：埠 `APB`（APB）；本模組的輸入埠（host_qp_addr、host_qp_rd_en）
- 輸出送往：`roce_ack_to_axis`（resp_data_be）；本層邏輯「本層邏輯」（host_qp_rd_valid）
- 參數：`R_CTRL = 2`、`R_WIDTH = 32`、`R_TOTL = 2*4`
- 原始碼：[L549](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L549-L553)

### `u_roce_icrc`（roce_icrc）

計算 ACK 封包的 ICRC 並附加在尾端。

- 輸入來自：`roce_ack_to_axis`（resp_*）
- 輸出送往：`u_axis_out_buffer`（crc_*）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L585](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L585-L588)

### `u_axis_out_buffer`（axis_buffer）

ACK 封包的輸出緩衝，輸出到 `o_axis_*`。

- 輸入來自：`u_roce_icrc`（crc_*）
- 輸出送往：埠 `o_axis_*`（o_axis_*）
- 參數：`IN_DWIDTH = W_DATA`、`OUT_DWIDTH = W_DATA`、`WAIT2SEND = 0`、`BUF_DEPTH = FIFO_DEPTH`、`OUTPUT_SKID = 0`、`NO_BACKPRESSURE = 0`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L612](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L612-L620)

### 本層邏輯「本層邏輯」

RoCE RC（可靠連線）接收端的 ACK / NAK 產生。每個封包的 header（Ethernet / IP / UDP / BTH）在 `i_hdr_valid` 時鎖存；`pending_*` 記住這個封包的資訊（是不是 STX 資料、是否為訊息的第一 / 最後封包、屬於哪個 sensor 通道），等封包收完（`i_pkt_done`，並帶有是否出錯）再決定回應。決策（依優先順序）：(1) 該通道尚未初始化——採用這個封包的 PSN 作為起點並 ACK；(2) 錯誤注入（測試用）——回 NAK 或 RNR NAK；(3) 啟用 RNR 且下游 STX 通道未就緒——回 RNR NAK（請對方稍後重送）；(4) PSN 等於期望值——接受，期望 PSN 加一、訊息結束時 MSN 加一，若封包要求 ACK（`ack_req`）就回 ACK；(5) PSN 大於期望值（中間掉包）——丟棄並回 NAK（sequence error，同一段只回一次，`has_nacked`）；(6) PSN 小於期望值（重複）——丟棄、不回應。新的 PSN / MSN 寫回每通道的狀態 RAM（`sts_ram_*`），回應封包由 `roce_ack_to_axis` 產生，丟棄判定（`pkt_err`）寫進 `err_fifo` 給資料路徑丟包。

- 輸入來自：`u_host_qp_ram`（host_qp_rd_valid）；本模組的輸入埠（i_eth_hdr 等 7 條）；埠 `i_vlan_*`（i_vlan_*）；`roce_ack_to_axis`（resp_busy）
- 輸出送往：`err_fifo`（pkt_err、pkt_err_wr）；`roce_ack_to_axis`（vlan_tuser_r_*）
- 詳細說明：[本層邏輯](roce_ack-logic.md)

## 運作細節

### `roce_ack`

見 [roce_ack.md](../rx_parser/roce_ack.md)。

在 `rx_parser` 內部，只在 `SIF_TX_ROCE_RC_ENABLE` 定義時實例化。對 RoCE RC（Reliable Connection）的 STX 封包做 PSN 檢查，回 ACK / NAK / RNR NAK，並讓 `rx_parser` 丟掉失序或重複的封包。這是 STX 路徑唯一的「背壓」機制：用 RNR NAK 讓 host 暫停重送。

| 項目 | 值 |
|---|---|
| 原始碼 | [`roce/roce_ack.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv)（643 行） |
| 實例 | [`rx_parser.sv#L601`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L601) |
| 時脈 | `i_pclk`（HIF） |

### 介面

| 方向 | 名稱 | 說明 |
|---|---|---|
| in | `i_eth_hdr`、`i_ip_hdr`、`i_udp_hdr`、`i_bth_hdr`、`i_hdr_valid` | `rx_parser` 抽出的 header |
| in | `i_is_stx` | 這個封包是 STX |
| in | `i_pkt_done`、`i_pkt_is_err` | 封包結束、FCS 或 LS afull 錯誤 |
| out | `o_empty`、`o_is_err`、`i_rd_en` | 每個封包一筆的錯誤 FIFO，介面和 `rx_parser` 的其他 metadata FIFO 一樣 |
| in | `i_stx_ready[N_QP-1:0]` | `tx_stream_buffer.o_stx_is_ready`（= 沒有 pause） |
| in | `i_ctrl_reg[31:0]` | `inst_dec_ack_ctrl` |
| out | `o_axis_*` | ACK/NAK 封包 → `eth_pkt` 第 2 埠 |
| APB | QP RAM | host 設定的 QP 資訊（只有 host 埠 0 的 RAM 回應 APB 讀取，見 [`HOLOLINK_top.sv#L464`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L464)） |

### 行為

#### PSN 判斷

`sif_idx = dest_qp[7:1] - 1`（[L360](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L360)）選出狀態 RAM 的位置，RAM 存 `{has_inited, has_nacked, msn[23:0], psn_exp[23:0]}`。每個封包依序判斷（[L269–L346](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L269-L346)）：

| 優先順序 | 條件 | 動作 | 回應 |
|---|---|---|---|
| 1 | 不是 RC STX | 不更新狀態，錯誤 = 0 | 無 |
| 2 | `!has_inited`（第一個封包） | `psn_exp = psn + 1` | ACK（若封包要求） |
| 3 | 錯誤注入 | 封包標為錯誤 | NAK 或 RNR NAK |
| 4 | `!i_stx_ready[sif_idx] && enable_rnr` | 封包標為錯誤 | **RNR NAK** |
| 5 | `psn == psn_exp` | `psn_exp + 1`，正常 | ACK（若 BTH `A` bit = 1） |
| 6 | `psn > psn_exp` | 封包標為錯誤（失序） | NAK（每個序列只送一次） |
| 7 | 其他（`psn < psn_exp`） | 封包標為錯誤（重複） | 無 |

`o_is_err = is_err & psn_check_enable`：只有 `psn_check_enable` 時，錯誤才會讓 `rx_parser` 丟包。

#### 決策時機

[roce_ack.sv#L219–L253](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L219-L253)：header 解析完（`i_hdr_valid`）時讀狀態 RAM、記下 `pending_*`，但**要等整個封包收完（`i_pkt_done`）才決定**：

- `i_pkt_is_err`（FCS 錯誤等）時不更新狀態、不送回應，FIFO 照樣寫一筆；寫入的值是 PSN 判斷分支的結果 `pkt_err`，PSN 正確的封包寫入 0，不一定是「錯誤」（[roce_ack.sv#L269–L345](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L269-L345)）。
- 決定與狀態回寫在同一拍完成（[roce_ack.sv#L256–L358](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L256-L358)）：`sts_ram_wren` 時 RAM 位址切到寫入位址。
- 狀態 RAM 每筆 50 bit：`[23:0]` 期望 PSN、`[47:24]` MSN、`[48]` 已送過 NAK、`[49]` 已初始化。`N_QP` 筆，用分散式 RAM，reset 清 0。

NAK 只送一次：送出 NAK 或 RNR NAK 後設 `has_nacked`，之後同一個 QP 的錯誤都不再回應，直到下一個依序封包被 ACK（`is_nacked` 在 ACK 時清 0，[roce_ack.sv#L376](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L376)）。

#### 回應封包

[roce_ack.sv#L476–L538](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L476-L538)：`vec_to_axis` 送出 58 byte header，經 `roce_icrc` 附加 ICRC，再進輸出 `axis_buffer`。

| 層 | 欄位 | 值 |
|---|---|---|
| Ethernet | dest / src | 請求的 src / dest MAC（對調） |
| IPv4 | 版本、DSCP、ID、flags、TTL、protocol | **從請求複製** |
| | total length | 48（UDP 8 + BTH 12 + AETH 4 + ICRC 4 + IP 20） |
| | checksum | 增量更新：`請求的 checksum + 請求的 length − 48`，再折回進位（） |
| | src / dest IP | 對調 |
| UDP | 埠 | **不對調**（兩邊都是 4791）；checksum 0 |
| BTH | opcode | `0x11`（RC Acknowledge） |
| | dest QP | QP RAM（`0x0000_3000` 起）的 `[23:0]`：host 端 QP。**只有 2 個 word**：`u_host_qp_ram` 固定 `R_CTRL = 2`，與 `N_QP` 無關（[roce_ack.sv#L549–L573](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L549-L573)）。內部讀取位址 `i_addr` 只有 `$clog2(2) = 1` bit，`sif_idx` 被截成最低位，所以 SIF TX 2、3 會讀到 SIF TX 0、1 的 host QP 與 RNR timer；APB 寫入 word 2 以上則回 `pslverr` / `0xBADADD12`（[s_apb_ram.sv#L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L85)）。 |
| | PSN | 狀態 RAM 中的期望 PSN：ACK 時等於被確認封包的 PSN；NAK 時是 HSB 期望的下一個 PSN |
| AETH | syndrome | 見下表 |
| | MSN | 更新後的 MSN（每個 `*_LAST` / `*_ONLY` 封包加 1） |

| 類型 | syndrome[7:5] | syndrome[4:0] |
|---|---|---|
| ACK | 0 | `1F`（credit 不使用） |
| RNR NAK | 1 | QP RAM 的 `[28:24]`（RNR timer） |
| NAK | 3 | 0（PSN sequence error） |

## 暫存器

[暫存器位址與欄位](roce_ack-regs.md)：`u_host_qp_ram`，共 1 個暫存器。

## 參考

<details markdown="1"><summary>參數（6）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `64` |  |
| `W_USER` | `1` |  |
| `HDR_BYTES` | `54` |  |
| `META_FIFO_DEPTH` | `16` |  |
| `N_QP` | `32` |  |
| `FIFO_DEPTH` | `512` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_parser`](README.md) | [`u_roce_ack`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L608) | `W_DATA = AXI_DWIDTH`、`W_USER = USER_WIDTH`、`HDR_BYTES = 54`、`N_QP = N_QP`、`META_FIFO_DEPTH = META_FIFO_DEPTH`、`FIFO_DEPTH = INP_FIFO_DEPTH` |

</details>

<details markdown="1"><summary>連線明細（16）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_roce_icrc` | `u_axis_out_buffer` | crc_* | `crc_tdata`、`crc_tkeep`、`crc_tlast`、`crc_tuser`、`crc_tvalid` |
| `u_host_qp_ram` | `roce_ack_to_axis` | resp_data_be | `resp_data_be` |
| `u_host_qp_ram` | `本層邏輯` | host_qp_rd_valid | `host_qp_rd_valid` |
| `APB（輸入）` | `u_host_qp_ram` | APB | `i_apb_m2s` |
| `其他（輸入）` | `u_host_qp_ram` | host_qp_addr、host_qp_rd_en | `host_qp_addr`、`host_qp_rd_en` |
| `其他（輸入）` | `其他（輸出）` | o_is_err | `o_is_err` |
| `其他（輸入）` | `roce_ack_to_axis` | resp_valid | `resp_valid` |
| `其他（輸入）` | `本層邏輯` | i_eth_hdr 等 7 條 | `i_eth_hdr`、`i_ip_hdr`、`i_is_stx`、`i_pkt_done`、`i_pkt_is_err`、`i_stx_ready`、`i_udp_hdr` |
| `其他（輸入）` | `err_fifo` | i_rd_en | `i_rd_en` |
| `i_vlan_*（輸入）` | `本層邏輯` | i_vlan_* | `i_vlan_tuser` |
| `err_fifo` | `其他（輸出）` | o_empty、o_is_err | `o_empty`、`o_is_err` |
| `u_axis_out_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `roce_ack_to_axis` | `本層邏輯` | resp_busy | `resp_busy` |
| `roce_ack_to_axis` | `u_roce_icrc` | resp_* | `resp_tdata`、`resp_tkeep`、`resp_tlast`、`resp_tuser`、`resp_tvalid` |
| `本層邏輯` | `err_fifo` | pkt_err、pkt_err_wr | `pkt_err`、`pkt_err_wr` |
| `本層邏輯` | `roce_ack_to_axis` | vlan_tuser_r_* | `vlan_tuser_r` |

</details>

<details markdown="1"><summary>埠（26）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `o_empty` | 輸出 | 1 |
| `o_is_err` | 輸出 | 1 |
| `i_rd_en` | 輸入 | 1 |
| `i_pkt_done` | 輸入 | 1 |
| `i_pkt_is_err` | 輸入 | 1 |
| `i_hdr_valid` | 輸入 | 1 |
| `i_is_stx` | 輸入 | 1 |
| `i_eth_hdr` | 輸入 | `eth_hdr` |
| `i_ip_hdr` | 輸入 | `ip_hdr` |
| `i_udp_hdr` | 輸入 | `udp_hdr` |
| `i_bth_hdr` | 輸入 | `bth_hdr` |
| `i_vlan_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_stx_ready` | 輸入 | `[N_QP-1:0]` |
| `i_ctrl_reg` | 輸入 | `[31:0]` |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[W_DATA-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `i_axis_tready` | 輸入 | 1 |

</details>

被誰使用：[`rx_parser`](README.md)（`u_roce_ack`）
