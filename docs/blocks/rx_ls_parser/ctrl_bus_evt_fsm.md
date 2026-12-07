# `ctrl_bus_evt_fsm`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › **`ctrl_bus_evt_fsm`**（`u_ctrl_bus_evt_fsm`）

## 功能綜觀

事件觸發的 APB 指令序列器，位於 `ctrl_bus_evt_int` 內。事件發生時依優先權選出一個事件，從 config RAM 讀出該事件對應的一段 APB 讀寫程式依序執行；逾時或錯誤時回報。

## 方塊圖

[![ctrl_bus_evt_fsm block view](ctrl_bus_evt_fsm.svg)](ctrl_bus_evt_fsm.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_config_ram` | [`s_apb_ram`](../lib/s_apb_ram.md) | 事件處理程序 RAM（APB 可寫）：每個事件對應一串 APB 讀寫命令，FSM 依序讀出執行。 |
| `u_reg_fifo` | [`reg_fifo`](../lib/reg_fifo.md) | 暫存待處理的事件向量。 |
| `u_priority_arb` | [`priority_arb`](../lib/priority_arb.md) | 同時有多個事件時，選出編號最小的事件先處理。 |
| 本層邏輯：本層邏輯 | — | 事件觸發的 APB 指令序列器：某個事件發生時，自動執行預先寫在 `u_config_ram` 裡的一段 APB 讀寫程式。 |

### `u_config_ram`（s_apb_ram）

事件處理程序 RAM（APB 可寫）：每個事件對應一串 APB 讀寫命令，FSM 依序讀出執行。

### `u_reg_fifo`（reg_fifo）

暫存待處理的事件向量。

### `u_priority_arb`（priority_arb）

同時有多個事件時，選出編號最小的事件先處理。

### 本層邏輯：本層邏輯

事件觸發的 APB 指令序列器：某個事件發生時，自動執行預先寫在 `u_config_ram` 裡的一段 APB 讀寫程式。(1) 事件排程：事件向量先進 `u_reg_fifo`；取出一筆後交給 `u_priority_arb` 依優先權逐一授權，`mask` 累積已服務的事件，全部服務完（且 FSM 閒置）才彈出 FIFO。(2) 指令執行（`evt_state`）：SET_ADDR 以事件編號為位址讀 RAM，得到這個事件程式的起始指標（LD_PTR / JUMP）；LD_CMD 讀一個命令字，其中每 2 bit 是一條指令的 opcode（最多 16 條為一組，`seq` 計數）；每條指令依序讀 APB 位址（LD_ADDR，位址全 1 表示程式結束 → APB_DONE）、資料（LD_DATA）、遮罩（LD_MASK），再發 APB 存取（APB_WAIT 等 `pready`）。opcode 有 WRITE（寫入）、READ（讀回並保存）、POLL（反覆讀，直到 `讀值 & 遮罩 == 資料` 才往下，`cnt` 控制重試）與 NOP。(3) 逾時：FSM 不在 IDLE 的時間超過 `i_timeout` 拍就中止回 IDLE，並記下是哪個事件逾時（`evt_vec_timeout`）；APB 回 `pserr` 時同樣中止並報 `o_error`。

## 暫存器

[暫存器位址與欄位](ctrl_bus_evt_fsm-regs.md)：`u_config_ram`，共 1 個暫存器。

## 相關

被誰使用：[`ctrl_bus_evt_int`](ctrl_bus_evt_int.md)（`u_ctrl_bus_evt_fsm`）
