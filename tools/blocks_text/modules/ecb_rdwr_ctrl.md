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
- header 檢查就失敗時（命令、flags、sequence 錯誤），FSM 進 `DCD_FLUSH` 時仍會寫 8 byte 到 pairs 緩衝區（`apb_cnt` 0–7），所以錯誤回應也帶一組 pair；data 為 0，addr 位置是 flush 當下的輸入 byte（推斷：即第一組 addr 的內容）。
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

握手是四相式（[ecb_rdwr_ctrl.sv#L651–L692](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L651-L692)）：HIF 端拉高 `apb_send_cmd` 並保持 → APB 端同步後執行一次 transaction，`CMD_DONE` 拉高 `apb_cmd_done` → HIF 端同步後放下 `apb_send_cmd` → APB 端看到放下才回 `CMD_IDLE`。每組 addr/data 都要一次完整往返（2 個方向各 2 級同步），所以 ECB 的吞吐量受 APB 時脈與 CDC 延遲限制。

跨時脈的資料：

| 訊號 | 方向 | 處理 | 為什麼安全 |
|---|---|---|---|
| `cmd_addr` | HIF → APB | 32 bit `data_sync` | 在 `apb_send_cmd` 拉高前至少 5 個 HIF 時脈就已固定；APB 端在 `send_cmd` 同步完成後再過 1 拍才拉 `psel` |
| `cmd_dout`（寫入資料） | HIF → APB | **沒有同步**，直接接到 `pwdata` | 視為靜態資料：在 `apb_send_cmd` 之前固定，整個 transaction 期間不變。合成時需要對這條路徑下 false path / max delay 約束（推斷） |
| `cmd_rddata` | APB → HIF | 32 bit `data_sync` | 在 `apb_cmd_done` 拉高前一個 APB 時脈就已鎖住 |
| `cmd_err` | APB → HIF | 與 `apb_cmd_done` 同一個 `data_sync` | 同時設定 |

**邊界情況**（R + I）：

| 情況 | 行為 |
|---|---|
| 封包在 header 收完前結束 | `DCD_HDR` 看到 `tlast` → `DCD_DONE`：**不回應**、不執行 |
| 封包在一組 pair 中途結束 | `DCD_DATA` 看到 `tlast` → `DCD_WAIT`：用不完整的 addr / data（`cmd_addr` / `cmd_dout` 只在 IDLE / FLUSH 清除，所以第一組以外的 pair，未收到的 byte 保留上一組的值；見注意事項 5）**仍然執行一次 APB 存取** |
| 一般 ECB 的 pair 數 | 由 `tlast` 決定，不看 UDP length；Ethernet 最小長度補齊的 byte 會被當成下一組 pair 的開頭。例如 `WR_BLOCK` 只帶 1 組時封包被補到 60 byte，多出的 4 byte 會觸發一次位址不完整的額外存取（R + X，見注意事項 5） |
| RoCE-ECB 的 pair 數 | 由 `total_pairs = (udp_len − 38) >> 3` 決定，ICRC 不會被當成資料 |
| RoCE-ECB 的 UDP length < 38 | `total_pairs` 下溢成很大的值；一般 ECB 不使用 `total_pairs`，不受影響 |
