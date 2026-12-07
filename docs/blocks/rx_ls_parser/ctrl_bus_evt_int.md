# `ctrl_bus_evt_int`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › **`ctrl_bus_evt_int`**（`u_evt_int`）

## 功能綜觀

周邊事件通知，位於 `rx_ls_parser` 內。周邊（I2C、SPI 等）的事件依暫存器致能觸發：先由 `ctrl_bus_evt_fsm` 執行事先設定的 APB 操作，再把事件內容組成通知封包送往 host。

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
| 本層邏輯：本層邏輯 | — | 把外部事件訊號（GPIO 等）轉成送給 host 的中斷封包。 |

### `data_glitch_filter`、`fsm_timeout_sync_inst`、`timeout_sync_inst`、`evt_vec_timeout_sync_inst`（data_sync）

時脈之間的同步器：`data_glitch_filter` 把事件向量同步到本模組時脈，`timeout_sync_inst` 把逾時設定送給 FSM，`evt_vec_timeout_sync_inst` 與 `fsm_timeout_sync_inst` 把逾時與錯誤狀態送回暫存器。

### `u_reg_map`（s_apb_reg）

事件中斷的 APB 暫存器：事件致能、逾時、目的 UDP port 等設定，以及錯誤 / 逾時狀態。

### `int_det_sync_inst`（pulse_sync）

偵測到事件時的脈衝（`int_det_apb`），同步後觸發 `u_ctrl_bus_evt_fsm`。

### `u_ctrl_bus_evt_fsm`（ctrl_bus_evt_fsm）

事件觸發後依 config RAM 執行一串 APB 操作（例如讀出周邊狀態），結果寫入事件 FIFO。

### `u_ctrl_evt_fifo`（sc_fifo）

事件內容 FIFO：存待送出的事件資料，本層邏輯讀出後交給 `int_to_axis` 組成通知封包。

### `int_to_axis`（vec_to_axis）

把一筆事件資料從向量轉成 AXIS 拍，從 `o_int_axis_tx_*` 送出。

### 本層邏輯：本層邏輯

把外部事件訊號（GPIO 等）轉成送給 host 的中斷封包。`evt_vec_sync` 是經過 glitch filter 同步後的事件向量；每個 bit 依設定只偵測上升沿、下降沿或兩者（`rising_mask` / `falling_mask`），偵測到時拉一拍 `int_det` 並把 `int_active` 設起——在軟體清除（`clear_event_mask` 的上升沿）之前同一個 bit 不會重複觸發。有任何事件且 FIFO 未滿就把事件向量寫進 `u_ctrl_evt_fifo`；`int_det & apb_interrupt_en` 另外送給 APB 中斷。讀出狀態機：FIFO 不空時讀一筆（IDLE → TRIG），觸發 `int_to_axis` 送出一個 18 byte 的事件封包，依序對每個 host 埠各送一次（XFER 等送完再換下一埠），全部送完回 IDLE。

## 運作機制

1. **中斷封包**：事件（GPIO、周邊 busy 變化、軟體觸發等）發生時，送一個 UDP 封包通知 host。
2. **暫存器序列器**：事件發生時，從 APB RAM 讀出預先寫好的「程式」，自動執行一連串 APB 讀、寫、輪詢。

`HOLOLINK_top` 輸入，`ctrl_bus_evt_int` 再把 bit 2、3 換成內部來源：

| Bit | 來源 |
|---|---|
| 0 | `i2c_busy` |
| 1 | `spi_busy` |
| 2 | 軟體事件（`ctrl_evt_sw_event[0]`） |
| 3 | 序列器逾時或 APB 錯誤 |
| 4 | `uart_irq` |
| 15:5 | 0 |
| 31:16 | `i_sif_event[15:0]`（板級） |

bit 16 以上的實際接法由各板級 top 決定。

### 邊緣偵測與中斷封包（HIF 時脈）

每個 bit 依 `rising` / `falling` 遮罩偵測上升、下降或兩者。偵測到時 `int_active[i]` 設 1 並保持，直到 `ctrl_evt_clear[i]` 出現上升緣。`int_active` 期間同一 bit 不再觸發。

每次有新事件，把 `{int_active, evt_vec, ptp_time[63:0]}`（16 byte）推入 FIFO；狀態機依序對**每個 host 埠**送一個 18 byte 的 UDP 封包到 `ctrl_evt_host_mac/ip/udp_port`。

### 序列器（APB 時脈）

`int_det & apb_interrupt_en` 的事件經 `pulse_sync` 進入序列器（`ctrl_bus_evt_fsm.sv`）。多個事件同時發生時，用 `priority_arb` 依序服務（index 小的先），全部服務完才處理下一批。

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
| `11` | 名為 NOP | addr | **不是空操作**：`OPCODE_NOP` 有定義但狀態機沒有判斷它。opcode bit 1 為 1，所以和 READ 一樣不前進 RAM 位址，`pwdata` 與 `val_mask` 都載入 addr 這個字本身；接著對 addr 做 APB 讀，進 `APB_COMPARE`，重複直到 `(rd & addr) == addr`（R） |

POLL 每次重讀之間有一段由計數器 `cnt` 決定的間隔。

**逾時與錯誤**：序列執行超過 `ctrl_evt_apb_timeout` 個 APB 時脈（0 = 不限）、或 APB 回 `pserr`，序列中止；同時觸發事件 bit 3，並在 `ctrl_evt_stat` 記錄是哪個事件逾時。計數器 `timer_cnt` 在 `i_aclk` 上加一，`HOLOLINK_top` 給 `u_rx_ls_parser`（`ctrl_bus_evt_int` 在它裡面）的 `i_aclk` 是 `i_apb_clk`，所以單位是一個 APB 週期。

## 暫存器

[暫存器位址與欄位](ctrl_bus_evt_int-regs.md)：`u_reg_map`，共 14 個暫存器。

## 相關

被誰使用：[`rx_ls_parser`](README.md)（`u_evt_int`）
