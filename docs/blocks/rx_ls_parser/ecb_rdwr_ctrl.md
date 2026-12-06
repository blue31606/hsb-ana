# `ecb_rdwr_ctrl`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **`ecb_rdwr_ctrl`**（`ecb_rdwr_ctrl_inst`）

## 功能綜觀

ECB（Ethernet Control Bus）命令處理器，位於 `rx_ls_parser` 內。host 以 UDP（或 RoCE WRITE）封包送來一串「APB 位址 + 資料」，本模組逐筆以 APB master 執行讀寫，再回一個帶狀態與讀回資料的回應封包。

原始碼：[`fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv)（777 行）。分類：控制・暫存器（APB）。

## 方塊圖

[![ecb_rdwr_ctrl block view](ecb_rdwr_ctrl.svg)](ecb_rdwr_ctrl.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | ECB 的 APB 暫存器：統計字，以及回應封包的 RoCE header 內容（`roce_hdr_data`）。 |
| `u_axis_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | ECB 命令封包的緩衝。 |
| `ecb_to_axis_rdresp` | [`vec_to_axis`](../lib/vec_to_axis.md) | 把回應的固定欄位（命令、序號、狀態碼等）從向量轉成 AXIS 拍，作為回應封包的開頭。 |
| `ecb_to_axis_roce_hdr` | [`vec_to_axis`](../lib/vec_to_axis.md) | 命令以 RoCE 封包送來時，把 RoCE header（來自 `u_reg_map`）轉成 AXIS 拍，放在回應封包前面。 |
| `u_apb_stat_sync`、`u_apb_ctrl_sync`、`u_rddata_sync`、`u_cmd_addr_sync` | [`data_sync`](../lib/data_sync.md) | HIF 時脈（封包處理）與 APB 時脈（暫存器存取）之間的同步器… |
| 本層邏輯「本層邏輯」 | — | ECB（Ethernet Control Bus）命令的解碼與執行… |

### `u_reg_map`（s_apb_reg）

ECB 的 APB 暫存器：統計字，以及回應封包的 RoCE header 內容（`roce_hdr_data`）。

- 輸入來自：埠 `APB`（APB）；本層邏輯「本層邏輯」（stat_reg）
- 輸出送往：`ecb_to_axis_roce_hdr`（roce_hdr_data）
- 參數：`N_CTRL = ecb_nctrl`、`N_STAT = ecb_nstat`、`W_OFST = w_ofst`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L75-L80)

### `u_axis_buffer`（axis_buffer）

ECB 命令封包的緩衝。收到的命令封包先存入，本層邏輯逐筆讀出命令（位址、資料），讀出的暫存器值也經由它組回回應的 payload。

- 輸入來自：`u_rddata_sync`（apb_axis_tdata）；埠 `i_axis_*`（apb_axis_*）；本層邏輯「本層邏輯」（apb_axis_*）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；本層邏輯「本層邏輯」（rsp_axis_*）
- 參數：`IN_DWIDTH = 8`、`OUT_DWIDTH = AXI_DWIDTH`、`WAIT2SEND = 1`、`BUF_DEPTH = MTU`、`ALMOST_FULL_DEPTH = MTU-40`、`DUAL_CLOCK = 0`
- 原始碼：[L506](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L506-L513)

### `ecb_to_axis_rdresp`（vec_to_axis）

把回應的固定欄位（命令、序號、狀態碼等）從向量轉成 AXIS 拍，作為回應封包的開頭。

- 輸入來自：本層邏輯「本層邏輯」（resp_data、resp_trigger）
- 輸出送往：本層邏輯「本層邏輯」（vec_axis_*、＋resp_vec_is_busy）；埠 `o_axis_*`（o_axis_*）
- 參數：`DATA_WIDTH = RESP_WIDTH*8`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L579](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L579-L582)

### `ecb_to_axis_roce_hdr`（vec_to_axis）

命令以 RoCE 封包送來時，把 RoCE header（來自 `u_reg_map`）轉成 AXIS 拍，放在回應封包前面。

- 輸入來自：`u_reg_map`（roce_hdr_data）；本層邏輯「本層邏輯」（ecb_is_roce、resp_trigger）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；本層邏輯「本層邏輯」（roce_axis_*、＋roce_hdr_is_busy）
- 參數：`DATA_WIDTH = ROCE_HDR_WIDTH*8`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L605](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L605-L608)

### `u_apb_stat_sync`、`u_apb_ctrl_sync`、`u_rddata_sync`、`u_cmd_addr_sync`（data_sync）

HIF 時脈（封包處理）與 APB 時脈（暫存器存取）之間的同步器：`u_apb_ctrl_sync` 把「送出 APB 命令」送到 APB 時脈，`u_cmd_addr_sync` 送命令位址與資料，`u_apb_stat_sync` 把「命令完成 / 錯誤」送回 HIF 時脈，`u_rddata_sync` 把讀回的資料送回 HIF 時脈。

- 輸入來自：本層邏輯「本層邏輯」（apb_cmd_done、cmd_err）；本層邏輯「本層邏輯」（apb_send_cmd）；本層邏輯「本層邏輯」（cmd_addr）；本層邏輯「本層邏輯」（cmd_rddata）
- 輸出送往：本層邏輯「本層邏輯」（apb_cmd_done_sync、cmd_err_sync）；本層邏輯「本層邏輯」（apb_send_cmd_sync）；埠 `APB`（APB）；`u_axis_buffer`（apb_axis_tdata）
- 參數：`DATA_WIDTH = 2`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`
- 原始碼：[L651](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L651-L655)

### 本層邏輯「本層邏輯」

ECB（Ethernet Control Bus）命令的解碼與執行：host 用 UDP（或 RoCE WRITE）封包送來「APB 位址 + 資料」對，FPGA 逐對執行 APB 讀寫，再回一個回應封包。(1) header 解碼（DCD_HDR）：逐 byte 計數，取出 host 的 MAC（byte 6–11）、IP（26–29）、UDP port（34–37，ECB 與 RoCE 兩種情況下 host / device 的 port 方向相反）、UDP 長度（38–39），以及 ECB 命令、旗標、序號（一般 ECB 在 byte 42–45，RoCE 封裝在 54–57，因為前面多了 BTH）。由 UDP 長度扣掉 header 算出這個封包帶幾對位址 / 資料（`total_pairs`）。(2) DCD_CHK_HDR 檢查命令與序號：序號不連續或命令不合法時不執行，直接回錯誤回應（DCD_FLUSH 丟掉其餘資料）；正確則記下序號。(3) DCD_DATA 每 8 byte 取一對：前 4 byte 是 `cmd_addr`、後 4 byte 是寫入資料 `cmd_dout`；DCD_WAIT 透過 `u_apb_ctrl_sync` 發 `apb_send_cmd` 跨到 APB 時脈執行，等 `apb_cmd_done` 回來；DCD_WAIT_STATUS 看是否出錯，若是區塊命令（`ecb_block`）且還有下一對就繼續，否則觸發回應。(4) 回應：`ecb_to_axis_roce_hdr`（RoCE 時）與 `ecb_to_axis_rdresp` 組出回應封包，讀命令帶回讀到的資料 `cmd_rddata`；APB 的讀值也經 `u_axis_buffer` 暫存。輸出的 host MAC / IP / port 與 `o_pld_len` 用來填回應封包的 header。

- 輸入來自：`u_apb_stat_sync`（apb_cmd_done_sync、cmd_err_sync）；`u_apb_ctrl_sync`（apb_send_cmd_sync）；埠 `i_axis_*`（i_axis_*）；`ecb_to_axis_rdresp`（vec_axis_*、＋resp_vec_is_busy）；`ecb_to_axis_roce_hdr`（roce_axis_*、＋roce_hdr_is_busy）；`u_axis_buffer`（rsp_axis_*）
- 輸出送往：`u_axis_buffer`（apb_axis_*）；`u_apb_stat_sync`（apb_cmd_done、cmd_err）；`u_apb_ctrl_sync`（apb_send_cmd）；`u_cmd_addr_sync`（cmd_addr）；`u_rddata_sync`（cmd_rddata）；`ecb_to_axis_roce_hdr`（ecb_is_roce、resp_trigger）；本模組的輸出埠（o_axis_is_roce_*、＋o_dev_udp_port 等 5 條）；埠 `o_axis_*`（o_axis_*）；`ecb_to_axis_rdresp`（resp_data、resp_trigger）；`u_reg_map`（stat_reg）
- 詳細說明：[本層邏輯](ecb_rdwr_ctrl-logic.md)

## 運作細節

### `ecb_rdwr_ctrl`（ECB 協定）

ECB 是 host 讀寫 HSB 所有暫存器的協定。每個 ECB 封包被拆成一或多個 APB transaction，由 `m_apb[0]` 執行。

#### 請求格式

offset 從 Ethernet header 開頭算（VLAN 已由 `rx_parser` 移除）：

| Offset | 一般 ECB（UDP 8192） | RoCE-ECB（UDP 4791 + BTH，dest QP = `roce_ecb_dest_qp`） |
|---|---|---|
| 6–11 | host MAC | 同左 |
| 26–29 | host IP | 同左 |
| 34–37 | UDP 埠（回應時對調） | UDP 埠（回應時不對調） |
| 38–39 | UDP length | 同左 |
| 42 | cmd | BTH opcode |
| 43 | flags | |
| 44–45 | sequence | |
| 46–47 | 保留 | |
| 54 / 55 / 56–57 | | cmd / flags / sequence |
| 48（RoCE：60）起 | `{addr[31:0], data[31:0]}` × N，big endian | 同左 |

RTL 的 `total_pairs = (udp_len − 22) >> 3`（RoCE：`(udp_len − 38) >> 3`）等於 **N − 1**（註解：「UDP header + RoCE header + ICRC + 1 pair」），與「已完成的 pair 數」`num_pairs` 比較，所以結束條件正確；一般 ECB 的 N 由 `tlast` 決定，`total_pairs` 只在 RoCE-ECB 使用。

#### 命令、flags、回應碼

| 命令 | 值 | 支援 |
|---|---|---|
| `WR_DWORD` | 0x04 | ✓（一組 addr/data） |
| `WR_BLOCK` | 0x09 | ✓（多組） |
| `RD_DWORD` | 0x14 | ✓ |
| `RD_BLOCK` | 0x19 | ✓ |
| 其他（`WR_BYTE`、`WR_WORD`、`RMW_BYTE`、`RD_BYTE`、`RD_WORD`、`GET_INFO`） | | ✗：回 `INVALID_CMD` |

| Flags | 意義 |
|---|---|
| bit 0 | `ACK_REQUEST`：**寫入命令沒有設這個 bit 時不送回應**（`drop_packet = !(flags[0] \|\| 讀取)`，[ecb_rdwr_ctrl.sv#L715](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L715)）；讀取命令一律回應 |
| bit 1 | `SEQUENCE_CHECK`：要求 `sequence == seq_num_latch + 1`。`seq_num_latch` 在 header 檢查通過時更新為這次的 sequence；之後若 APB 回錯誤，恢復成前一個值，host 可以用同一個 sequence 重送（[ecb_rdwr_ctrl.sv#L329–L347](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L329-L347)、[ecb_rdwr_ctrl.sv#L387–L389](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L387-L389)） |
| bit 7:2 | 必須為 0，否則回 `INVALID_FLAGS` |

回應碼（[L558–L574](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L558-L574)），依優先順序：

| 條件 | 回應碼 |
|---|---|
| 命令不支援 | 0x04 `INVALID_CMD` |
| flags 保留位元不為 0 | 0x06 `INVALID_FLAGS` |
| sequence 檢查失敗 | 0x0B `SEQUENCE_CHECK_FAIL` |
| APB 回 `pserr`（例如位址不存在、逾時） | 0x03 `INVALID_ADDR` |
| 其他 | 0x00 `SUCCESS` |

host 軟體另外定義了 0x02、0x05、0x07–0x0A，RTL 沒有產生這些值。

#### 回應格式

[ecb_rdwr_ctrl.sv#L697–L765](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L697-L765)：

| 部分 | 長度 | 內容 |
|---|---|---|
| （RoCE-ECB）RoCE header | BTH + RETH + ImmDt | 見下 |
| header | 6 byte | `{cmd_code, flags, sequence[15:0], resp_code, 0x00}` |
| pairs | 8 byte × N | 每組 `{addr, data}`。addr 是請求中的位址原樣送回；data 寫入時為 0、讀取時為讀回值 |
| sequence | 2 byte | `seq_num_latch`：最後一次被接受的 sequence |
| 補齊 | 0 或 2 byte | N ≤ 1 時補 2 byte 0，讓 UDP payload 固定 18 byte（整個 Ethernet frame 60 byte） |

- `cmd_code`：命令有效時為 `{3'b100, is_read, cmd[3:0]}`，例如 `WR_DWORD` → 0x84、`RD_DWORD` → 0x94；無效時原樣送回。
- `pld_len = 6 + 2 + 8 × N`（N ≤ 1 時固定 18）。
- 回應的 pairs 先寫進 `axis_buffer`（深度 MTU、`WAIT2SEND = 1`），整個請求處理完才開始送，所以回應一定在所有 APB 存取之後。
- header 檢查就失敗時（命令、flags、sequence 錯誤），FSM 進 `DCD_FLUSH` 時仍會寫 8 byte 到 pairs 緩衝區（`apb_cnt` 0–7），所以錯誤回應也帶一組 pair；data 為 0，addr 位置是 flush 當下的輸入 byte。
- APB 在 block 命令中途回錯誤：已完成的 pairs 與出錯的那一組都在回應中，之後的 pairs **不執行**，回應碼 `INVALID_ADDR`。

**RoCE-ECB 回應**（[ecb_rdwr_ctrl.sv#L598–L643](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L598-L643)）：前面加 BTH + RETH + ImmDt，整個回應以 **RDMA WRITE with Immediate**（opcode `0x2B`）寫到 host 記憶體：

| 欄位 | 來源 |
|---|---|
| dest QP / P_Key / R_Key | `ecb_dest_qp` / `ecb_pkey` / `ecb_rkey` 暫存器 |
| VA | `{ecb_addr_msb, ecb_addr_lsb}`（每次都寫同一個位址） |
| PSN | 內部計數，每送一個 RoCE-ECB 回應加 1 |
| ImmDt | `{16'h0, sequence}` |
| UDP 埠 | 不對調（來源埠仍是請求的來源埠） |

#### 兩個狀態機

**解碼（HIF 時脈，[L277–L424](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L277-L424)）**：

| 狀態 | 動作 |
|---|---|
| `DCD_IDLE` | 等 ECB 或 RoCE-ECB 封包 |
| `DCD_HDR` | 逐 byte 收 header 到 byte 47（RoCE：59） |
| `DCD_CHK_HDR` | 檢查 cmd / flags / sequence；有錯直接 `DCD_FLUSH` 並送回應 |
| `DCD_DATA` | 收 8 byte addr/data |
| `DCD_WAIT` | 送 APB 命令到 APB 時脈，等完成 |
| `DCD_WAIT_STATUS` | APB 錯誤 → `DCD_FLUSH`；block 命令且還有資料 → `DCD_LATCH_WRITE` 再回 `DCD_DATA`；否則 `DCD_FLUSH` |
| `DCD_FLUSH` | 吃掉封包剩餘部分，送出回應 |

**APB（APB 時脈，[L437–L482](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L437-L482)）**：`CMD_IDLE → CMD_SEND → CMD_DONE`，一次一個 APB transaction。位址低 2 bit 強制為 0（只支援 32-bit 對齊）。

握手是四相式（[ecb_rdwr_ctrl.sv#L651–L692](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L651-L692)）：HIF 端拉高 `apb_send_cmd` 並保持 → APB 端同步後執行一次 transaction，`CMD_DONE` 拉高 `apb_cmd_done` → HIF 端同步後放下 `apb_send_cmd` → APB 端看到放下才回 `CMD_IDLE`。每組 addr/data 都要一次完整往返（2 個方向各 2 級同步）。

跨時脈的資料：

| 訊號 | 方向 | 處理 | 為什麼安全 |
|---|---|---|---|
| `cmd_addr` | HIF → APB | 32 bit `data_sync` | 在 `apb_send_cmd` 拉高前至少 5 個 HIF 時脈就已固定；APB 端在 `send_cmd` 同步完成後再過 1 拍才拉 `psel` |
| `cmd_dout`（寫入資料） | HIF → APB | **沒有同步**，直接接到 `pwdata` | 視為靜態資料：在 `apb_send_cmd` 之前固定，整個 transaction 期間不變。合成時需要對這條路徑下 false path / max delay 約束 |
| `cmd_rddata` | APB → HIF | 32 bit `data_sync` | 在 `apb_cmd_done` 拉高前一個 APB 時脈就已鎖住 |
| `cmd_err` | APB → HIF | 與 `apb_cmd_done` 同一個 `data_sync` | 同時設定 |

**邊界情況**：

| 情況 | 行為 |
|---|---|
| 封包在 header 收完前結束 | `DCD_HDR` 看到 `tlast` → `DCD_DONE`：**不回應**、不執行 |
| 封包在一組 pair 中途結束 | `DCD_DATA` 看到 `tlast` → `DCD_WAIT`：用不完整的 addr / data（`cmd_addr` / `cmd_dout` 只在 IDLE / FLUSH 清除，所以第一組以外的 pair，未收到的 byte 保留上一組的值）**仍然執行一次 APB 存取** |
| 一般 ECB 的 pair 數 | 由 `tlast` 決定，不看 UDP length；Ethernet 最小長度補齊的 byte 會被當成下一組 pair 的開頭。例如 `WR_BLOCK` 只帶 1 組時封包被補到 60 byte，多出的 4 byte 會觸發一次位址不完整的額外存取 |
| RoCE-ECB 的 pair 數 | 由 `total_pairs = (udp_len − 38) >> 3` 決定，ICRC 不會被當成資料 |
| RoCE-ECB 的 UDP length < 38 | `total_pairs` 下溢成很大的值；一般 ECB 不使用 `total_pairs`，不受影響 |

## 暫存器

[暫存器位址與欄位](ecb_rdwr_ctrl-regs.md)：`u_reg_map`，共 7 個暫存器。

## 參考

<details markdown="1"><summary>參數（4）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `W_USER` | `1` |  |
| `MTU` | `1500` |  |
| `SYNC_CLK` | `0` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_ls_parser`](README.md) | [`ecb_rdwr_ctrl_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L224) | `AXI_DWIDTH = AXI_LS_DWIDTH`、`W_USER = AXI_UWIDTH+W_NUM_HOST`、`MTU = MTU`、`SYNC_CLK = SYNC_CLK` |

</details>

<details markdown="1"><summary>連線明細（24）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_apb_stat_sync` | `本層邏輯` | apb_cmd_done_sync、cmd_err_sync | `apb_cmd_done_sync`、`cmd_err_sync` |
| `u_apb_ctrl_sync` | `本層邏輯` | apb_send_cmd_sync | `apb_send_cmd_sync` |
| `u_cmd_addr_sync` | `APB（輸出）` | APB | `o_apb_m2s` |
| `u_rddata_sync` | `u_axis_buffer` | apb_axis_tdata | `apb_axis_tdata` |
| `u_reg_map` | `ecb_to_axis_roce_hdr` | roce_hdr_data | `roce_hdr_data` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_axis_buffer` | apb_axis_* | `apb_axis_tdata` |
| `i_axis_*（輸入）` | `本層邏輯` | i_axis_* | `i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `ecb_to_axis_rdresp` | `本層邏輯` | vec_axis_*<br/>＋resp_vec_is_busy | `resp_vec_is_busy`、`vec_axis_tlast`、`vec_axis_tvalid` |
| `ecb_to_axis_roce_hdr` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata` |
| `ecb_to_axis_roce_hdr` | `本層邏輯` | roce_axis_*<br/>＋roce_hdr_is_busy | `roce_axis_tlast`、`roce_axis_tvalid`、`roce_hdr_is_busy` |
| `u_axis_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata` |
| `u_axis_buffer` | `本層邏輯` | rsp_axis_* | `rsp_axis_tlast`、`rsp_axis_tvalid` |
| `ecb_to_axis_rdresp` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata` |
| `本層邏輯` | `u_axis_buffer` | apb_axis_* | `apb_axis_tlast`、`apb_axis_tvalid` |
| `本層邏輯` | `u_apb_stat_sync` | apb_cmd_done、cmd_err | `apb_cmd_done`、`cmd_err` |
| `本層邏輯` | `u_apb_ctrl_sync` | apb_send_cmd | `apb_send_cmd` |
| `本層邏輯` | `u_cmd_addr_sync` | cmd_addr | `cmd_addr` |
| `本層邏輯` | `u_rddata_sync` | cmd_rddata | `cmd_rddata` |
| `本層邏輯` | `ecb_to_axis_roce_hdr` | ecb_is_roce、resp_trigger | `ecb_is_roce`、`resp_trigger` |
| `本層邏輯` | `其他（輸出）` | o_axis_is_roce_*<br/>＋o_dev_udp_port 等 5 條 | `o_axis_is_roce`、`o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port`、`o_pld_len` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `本層邏輯` | `ecb_to_axis_rdresp` | resp_data、resp_trigger | `resp_data`、`resp_trigger` |
| `本層邏輯` | `u_reg_map` | stat_reg | `stat_reg` |

</details>

<details markdown="1"><summary>埠（26）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_axis_tvalid` | 輸入 | `[1:0]` |
| `i_axis_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_tlast` | 輸入 | 1 |
| `i_axis_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_tkeep` | 輸入 | `[(AXI_DWIDTH/8)-1:0]` |
| `o_axis_tready` | 輸出 | `[1:0]` |
| `o_host_mac_addr` | 輸出 | `[47:0]` |
| `o_host_ip_addr` | 輸出 | `[31:0]` |
| `o_host_udp_port` | 輸出 | `[15:0]` |
| `o_pld_len` | 輸出 | `[15:0]` |
| `o_dev_udp_port` | 輸出 | `[15:0]` |
| `o_apb_m2s` | 輸出 | `apb_m2s` |
| `i_apb_s2m` | 輸入 | `apb_s2m` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tkeep` | 輸出 | `[(AXI_DWIDTH/8)-1:0]` |
| `o_axis_is_roce` | 輸出 | 1 |
| `i_axis_tready` | 輸入 | 1 |

</details>

被誰使用：[`rx_ls_parser`](README.md)（`ecb_rdwr_ctrl_inst`）
