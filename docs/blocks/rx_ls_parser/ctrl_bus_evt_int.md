# `ctrl_bus_evt_int`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **`ctrl_bus_evt_int`**（`u_evt_int`）

## 功能綜觀

周邊事件通知，位於 `rx_ls_parser` 內。周邊（I2C、SPI 等）的事件依暫存器致能觸發：先由 `ctrl_bus_evt_fsm` 執行事先設定的 APB 操作，再把事件內容組成通知封包送往 host。

原始碼：[`fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv)（416 行）。分類：周邊介面。

## 方塊圖

[![ctrl_bus_evt_int block view](ctrl_bus_evt_int.svg)](ctrl_bus_evt_int.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `data_glitch_filter`、`fsm_timeout_sync_inst`、`timeout_sync_inst`、`evt_vec_timeout_sync_inst` | [`data_sync`](../lib/data_sync.md) | 時脈之間的同步器：`data_glitch_filter` 把事件向量同步到本模組時脈… |
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | 事件中斷的 APB 暫存器：事件致能、逾時、目的 UDP port 等設定，以及錯誤 / 逾時狀態。 |
| `int_det_sync_inst` | [`pulse_sync`](../lib/pulse_sync.md) | 偵測到事件時的脈衝（`int_det_apb`），同步後觸發 `u_ctrl_bus_evt_fsm`。 |
| `u_ctrl_bus_evt_fsm` | [`ctrl_bus_evt_fsm`](ctrl_bus_evt_fsm.md) | 事件觸發後依 config RAM 執行一串 APB 操作（例如讀出周邊狀態），結果寫入事件 FIFO。 |
| `u_ctrl_evt_fifo` | [`sc_fifo`](../lib/sc_fifo.md) | 事件內容 FIFO：存待送出的事件資料，本層邏輯讀出後交給 `int_to_axis` 組成通知封包。 |
| `int_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) | 把一筆事件資料從向量轉成 AXIS 拍，從 `o_int_axis_tx_*` 送出。 |
| 本層邏輯「本層邏輯」 | — | 把外部事件訊號（GPIO 等）轉成送給 host 的中斷封包。 |

### `data_glitch_filter`、`fsm_timeout_sync_inst`、`timeout_sync_inst`、`evt_vec_timeout_sync_inst`（data_sync）

時脈之間的同步器：`data_glitch_filter` 把事件向量同步到本模組時脈，`timeout_sync_inst` 把逾時設定送給 FSM，`evt_vec_timeout_sync_inst` 與 `fsm_timeout_sync_inst` 把逾時與錯誤狀態送回暫存器。

- 輸入來自：`u_reg_map`（timeout）；`u_reg_map`（w_evt_vec）；本模組的輸入埠（w_evt_vec）；`u_ctrl_bus_evt_fsm`（evt_vec_timeout）；`u_ctrl_bus_evt_fsm`（fsm_error、fsm_timeout）
- 輸出送往：本層邏輯「本層邏輯」（evt_vec_sync）；`u_reg_map`（stat_reg）；`u_reg_map`（stat_reg）；`u_ctrl_bus_evt_fsm`（timeout_sync）
- 參數：`DATA_WIDTH = W_EVENT`
- 原始碼：[L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L89-L91)

### `u_reg_map`（s_apb_reg）

事件中斷的 APB 暫存器：事件致能、逾時、目的 UDP port 等設定，以及錯誤 / 逾時狀態。

- 輸入來自：`evt_vec_timeout_sync_inst`（stat_reg）；`fsm_timeout_sync_inst`（stat_reg）；埠 `APB`（APB）
- 輸出送往：本模組的輸出埠（o_dev_udp_port 等 4 條）；埠 `o_int_axis_tx_*`（o_int_axis_tx_tuser）；`timeout_sync_inst`（timeout）；`data_glitch_filter`（w_evt_vec）
- 參數：`N_CTRL = ctrl_evt_nctrl`、`N_STAT = ctrl_evt_nstat`、`W_OFST = w_ofst`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L105-L110)

### `int_det_sync_inst`（pulse_sync）

偵測到事件時的脈衝（`int_det_apb`），同步後觸發 `u_ctrl_bus_evt_fsm`。

- 輸入來自：本層邏輯「本層邏輯」（int_det_apb）
- 輸出送往：`u_ctrl_bus_evt_fsm`（int_det_sync）
- 所在區塊：for `gen_int_det_sync`（j<W_EVENT）
- 原始碼：[L240](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L240)

### `u_ctrl_bus_evt_fsm`（ctrl_bus_evt_fsm）

事件觸發後依 config RAM 執行一串 APB 操作（例如讀出周邊狀態），結果寫入事件 FIFO。

- 輸入來自：埠 `APB`（APB）；`int_det_sync_inst`（int_det_sync）；`timeout_sync_inst`（timeout_sync）
- 輸出送往：`evt_vec_timeout_sync_inst`（evt_vec_timeout）；`fsm_timeout_sync_inst`（fsm_error、fsm_timeout）；埠 `APB`（APB）
- 參數：全部直接沿用本模組的同名參數
- 原始碼：[L269](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L269-L271)

### `u_ctrl_evt_fifo`（sc_fifo）

事件內容 FIFO：存待送出的事件資料，本層邏輯讀出後交給 `int_to_axis` 組成通知封包。

- 輸入來自：本模組的輸入埠（evt_fifo_wrdata）；本層邏輯「本層邏輯」（evt_fifo_rden）
- 輸出送往：本層邏輯「本層邏輯」（evt_fifo_aempty 等 7 條）；`int_to_axis`（axis_data_be）
- 參數：`DATA_WIDTH = W_FIFO`、`FIFO_DEPTH = W_EVENT`、`MEM_STYLE = "BLOCK"`
- 原始碼：[L309](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L309-L313)

### `int_to_axis`（vec_to_axis）

把一筆事件資料從向量轉成 AXIS 拍，從 `o_int_axis_tx_*` 送出。

- 輸入來自：`u_ctrl_evt_fifo`（axis_data_be）；本層邏輯「本層邏輯」（trigger）
- 輸出送往：本層邏輯「本層邏輯」（axis_is_busy_*）；埠 `o_int_axis_tx_*`（o_int_axis_tx_*）
- 參數：`DATA_WIDTH = W_FIFO+16`、`PADDED_WIDTH = 18*8`、`REG_DATA = 0`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L389](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L389-L394)

### 本層邏輯「本層邏輯」

把外部事件訊號（GPIO 等）轉成送給 host 的中斷封包。`evt_vec_sync` 是經過 glitch filter 同步後的事件向量；每個 bit 依設定只偵測上升沿、下降沿或兩者（`rising_mask` / `falling_mask`），偵測到時拉一拍 `int_det` 並把 `int_active` 設起——在軟體清除（`clear_event_mask` 的上升沿）之前同一個 bit 不會重複觸發。有任何事件且 FIFO 未滿就把事件向量寫進 `u_ctrl_evt_fifo`；`int_det & apb_interrupt_en` 另外送給 APB 中斷。讀出狀態機：FIFO 不空時讀一筆（IDLE → TRIG），觸發 `int_to_axis` 送出一個 18 byte 的事件封包，依序對每個 host 埠各送一次（XFER 等送完再換下一埠），全部送完回 IDLE。

- 輸入來自：`int_to_axis`（axis_is_busy_*）；`u_ctrl_evt_fifo`（evt_fifo_aempty 等 7 條）；`data_glitch_filter`（evt_vec_sync）
- 輸出送往：`u_ctrl_evt_fifo`（evt_fifo_rden）；`int_det_sync_inst`（int_det_apb）；本模組的輸出埠（o_pld_len）；`int_to_axis`（trigger）
- 詳細說明：[本層邏輯](ctrl_bus_evt_int-logic.md)

## 運作細節

1. **中斷封包**：事件（GPIO、周邊 busy 變化、軟體觸發等）發生時，送一個 UDP 封包通知 host。
2. **暫存器序列器**：事件發生時，從 APB RAM 讀出預先寫好的「程式」，自動執行一連串 APB 讀、寫、輪詢。host 軟體用它做 I2C 交易等需要多步暫存器操作的工作，省掉多次 ECB 往返。

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`ctrl_bus_evt/ctrl_bus_evt_int.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv) | 415 | 邊緣偵測、中斷封包、暫存器 |
| [`ctrl_bus_evt/ctrl_bus_evt_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv) | 391 | 序列器 FSM、APB RAM |

實例：`rx_ls_parser` 內（`u_evt_int`）。### 事件向量

`HOLOLINK_top` 輸入（[L528](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L528)），`ctrl_bus_evt_int` 再把 bit 2、3 換成內部來源（[L84–L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L84-L87)）：

| Bit | 來源 |
|---|---|
| 0 | `i2c_busy` |
| 1 | `spi_busy` |
| 2 | 軟體事件（`ctrl_evt_sw_event[0]`） |
| 3 | 序列器逾時或 APB 錯誤 |
| 4 | `uart_irq` |
| 15:5 | 0 |
| 31:16 | `i_sif_event[15:0]`（板級） |

host 軟體的 `Hololink::Event` 列舉（`hololink.hpp` 第 465 行起）使用同一組 bit，並約定了板級事件的用法：

| Bit | `Hololink::Event` |
|---|---|
| 0 | `I2C_BUSY` |
| 2 | `SW_EVENT` |
| 16 / 17 | `SIF_0_FRAME_END` / `SIF_1_FRAME_END` |
| 18 / 19 | `GPIO0` / `GPIO1` |
| 20 / 21 | `SIF_0_FRAME_START` / `SIF_1_FRAME_START` |

bit 16 以上的實際接法由各板級 top 決定。

### 行為

#### 邊緣偵測與中斷封包（HIF 時脈）

[L191–L228](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L191-L228)：每個 bit 依 `rising` / `falling` 遮罩偵測上升、下降或兩者。偵測到時 `int_active[i]` 設 1 並保持，直到 `ctrl_evt_clear[i]` 出現上升緣。`int_active` 期間同一 bit 不再觸發。

每次有新事件，把 `{int_active, evt_vec, ptp_time[63:0]}`（16 byte）推入 FIFO；狀態機依序對**每個 host 埠**送一個 18 byte 的 UDP 封包到 `ctrl_evt_host_mac/ip/udp_port`。

#### 序列器（APB 時脈）

`int_det & apb_interrupt_en` 的事件經 `pulse_sync` 進入序列器（[`ctrl_bus_evt_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv)）。多個事件同時發生時，用 `priority_arb` 依序服務（index 小的先），全部服務完才處理下一批。

**RAM 配置**（APB RAM 1，基底 `0x0000_2000`，host `APB_RAM`）：

| Word | 內容 |
|---|---|
| 0–31 | 事件 `i` 的序列起點（byte 位址，`>> 2` 後當 word index） |
| 其他 | 序列內容 |

**序列格式**：

```
cmd word      : 16 個 2-bit opcode，bit [2k+1:2k] 是第 k 個指令
指令 k        : addr, data[, mask]
...
addr = 0xFFFF_FFFF 表示序列結束
16 個指令用完後讀下一個 cmd word
```

| Opcode | 名稱 | 字數 | 動作 |
|---|---|---|---|
| `01` | WRITE | addr, data | APB 寫 |
| `10` | READ | addr, (空位) | APB 讀，結果**寫回 RAM** 的空位，host 之後用 ECB 讀 |
| `00` | POLL | addr, value, mask | APB 讀，重複直到 `(rd & mask) == value` |
| `11` | 名為 NOP | addr | **不是空操作**：`OPCODE_NOP` 有定義但狀態機沒有判斷它。opcode bit 1 為 1，所以和 READ 一樣不前進 RAM 位址，`pwdata` 與 `val_mask` 都載入 addr 這個字本身；接著對 addr 做 APB 讀，進 `APB_COMPARE`，重複直到 `(rd & addr) == addr`（[ctrl_bus_evt_fsm.sv#L304–L360](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L304-L360)；R） |

POLL 每次重讀之間有一段由計數器 `cnt` 決定的間隔。

**逾時與錯誤**：序列執行超過 `ctrl_evt_apb_timeout` 個 APB 時脈（0 = 不限）、或 APB 回 `pserr`，序列中止；同時觸發事件 bit 3，並在 `ctrl_evt_stat` 記錄是哪個事件逾時。計數器 `timer_cnt` 在 `i_aclk` 上加一（[ctrl_bus_evt_fsm.sv#L197–L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L197-L214)），`HOLOLINK_top` 給 `u_rx_ls_parser`（`ctrl_bus_evt_int` 在它裡面）的 `i_aclk` 是 `i_apb_clk`（[HOLOLINK_top.sv#L480](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L480)），所以單位是一個 APB 週期。

#### host 的用法範例

`hololink.cpp` 的 I2C 實作（約第 2600 行）：把一整筆 I2C 交易（設定位址、啟動、輪詢 busy、讀資料）編成序列，掛在軟體事件上，然後寫 `CTRL_EVT_SW_EVENT = 1 → 0` 觸發，最後從 RAM 讀結果。

## 暫存器

[暫存器位址與欄位](ctrl_bus_evt_int-regs.md)：`u_reg_map`，共 14 個暫存器。

## 參考

<details markdown="1"><summary>參數（4）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `NUM_HOST` | `1` |  |
| `W_EVENT` | `32` |  |
| `SYNC_CLK` | `0` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_ls_parser`](README.md) | [`u_evt_int`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L314) | `AXI_DWIDTH = AXI_LS_DWIDTH`、`NUM_HOST = NUM_HOST`、`W_EVENT = 32`、`SYNC_CLK = SYNC_CLK` |

</details>

<details markdown="1"><summary>連線明細（24）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `int_to_axis` | `本層邏輯` | axis_is_busy_* | `axis_is_busy` |
| `u_reg_map` | `其他（輸出）` | o_dev_udp_port 等 4 條 | `o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port` |
| `u_reg_map` | `o_int_axis_tx_*（輸出）` | o_int_axis_tx_tuser | `o_int_axis_tx_tuser` |
| `u_reg_map` | `timeout_sync_inst` | timeout | `timeout` |
| `u_reg_map` | `data_glitch_filter` | w_evt_vec | `w_evt_vec` |
| `u_ctrl_evt_fifo` | `本層邏輯` | evt_fifo_aempty 等 7 條 | `evt_fifo_aempty`、`evt_fifo_afull`、`evt_fifo_empty`、`evt_fifo_full`、`evt_fifo_over`、`evt_fifo_rdval`、`evt_fifo_under` |
| `u_ctrl_evt_fifo` | `int_to_axis` | axis_data_be | `axis_data_be` |
| `其他（輸入）` | `data_glitch_filter` | w_evt_vec | `w_evt_vec` |
| `data_glitch_filter` | `本層邏輯` | evt_vec_sync | `evt_vec_sync` |
| `u_ctrl_bus_evt_fsm` | `evt_vec_timeout_sync_inst` | evt_vec_timeout | `evt_vec_timeout` |
| `evt_vec_timeout_sync_inst` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_ctrl_bus_evt_fsm` | `fsm_timeout_sync_inst` | fsm_error、fsm_timeout | `fsm_error`、`fsm_timeout` |
| `fsm_timeout_sync_inst` | `u_reg_map` | stat_reg | `stat_reg` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `APB（輸入）` | `u_ctrl_bus_evt_fsm` | APB | `i_apb_m2s_ram` |
| `其他（輸入）` | `u_ctrl_evt_fifo` | evt_fifo_wrdata | `evt_fifo_wrdata` |
| `int_det_sync_inst` | `u_ctrl_bus_evt_fsm` | int_det_sync | `int_det_sync` |
| `u_ctrl_bus_evt_fsm` | `APB（輸出）` | APB | `o_apb_m2s` |
| `int_to_axis` | `o_int_axis_tx_*（輸出）` | o_int_axis_tx_* | `o_int_axis_tx_tdata`、`o_int_axis_tx_tkeep`、`o_int_axis_tx_tlast`、`o_int_axis_tx_tvalid` |
| `timeout_sync_inst` | `u_ctrl_bus_evt_fsm` | timeout_sync | `timeout_sync` |
| `本層邏輯` | `u_ctrl_evt_fifo` | evt_fifo_rden | `evt_fifo_rden` |
| `本層邏輯` | `int_det_sync_inst` | int_det_apb | `int_det_apb` |
| `本層邏輯` | `其他（輸出）` | o_pld_len | `o_pld_len` |
| `本層邏輯` | `int_to_axis` | trigger | `trigger` |

</details>

<details markdown="1"><summary>埠（23）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `pclk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `aclk` | 輸入 | 1 |
| `arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_apb_m2s_ram` | 輸入 | `apb_m2s` |
| `o_apb_s2m_ram` | 輸出 | `apb_s2m` |
| `o_apb_m2s` | 輸出 | `apb_m2s` |
| `i_apb_s2m` | 輸入 | `apb_s2m` |
| `i_ptp` | 輸入 | `[79:0]` |
| `evt_vec` | 輸入 | `[W_EVENT-1:0]` |
| `o_host_mac_addr` | 輸出 | `[47:0]` |
| `o_host_ip_addr` | 輸出 | `[31:0]` |
| `o_host_udp_port` | 輸出 | `[15:0]` |
| `o_dev_udp_port` | 輸出 | `[15:0]` |
| `o_pld_len` | 輸出 | `[15:0]` |
| `o_int_axis_tx_tvalid` | 輸出 | 1 |
| `o_int_axis_tx_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_int_axis_tx_tlast` | 輸出 | 1 |
| `o_int_axis_tx_tuser` | 輸出 | `[16+W_NUM_HOST:0]` |
| `o_int_axis_tx_tkeep` | 輸出 | `[AXI_KWIDTH-1:0]` |
| `i_int_axis_tx_tready` | 輸入 | 1 |

</details>

被誰使用：[`rx_ls_parser`](README.md)（`u_evt_int`）
