# `ctrl_bus_evt_fsm`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › **`ctrl_bus_evt_fsm`**（`u_ctrl_bus_evt_fsm`）

## 功能綜觀

事件觸發的 APB 指令序列器，位於 `ctrl_bus_evt_int` 內。事件發生時依優先權選出一個事件，從 config RAM 讀出該事件對應的一段 APB 讀寫程式依序執行；逾時或錯誤時回報。

原始碼：[`fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv)（392 行）。分類：控制・暫存器・周邊。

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
| 本層邏輯「本層邏輯」 | — | 事件觸發的 APB 指令序列器：某個事件發生時，自動執行預先寫在 `u_config_ram` 裡的一段 APB 讀寫程式。 |

### `u_config_ram`（s_apb_ram）

事件處理程序 RAM（APB 可寫）：每個事件對應一串 APB 讀寫命令，FSM 依序讀出執行。

- 輸入來自：埠 `APB`（APB）；本層邏輯「本層邏輯」（ram_addr 等 4 條）
- 輸出送往：本層邏輯「本層邏輯」（ram_data、ram_data_valid）
- 參數：`R_CTRL = 1024`、`R_WIDTH = 32`、`R_TOTL = 2**12`
- 原始碼：[L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L75-L79)

### `u_reg_fifo`（reg_fifo）

暫存待處理的事件向量。

- 輸入來自：本模組的輸入埠（i_evt_vec）；本層邏輯「本層邏輯」（fifo_rd）
- 輸出送往：`u_priority_arb`（req）；本層邏輯「本層邏輯」（fifo_dval、fifo_empty）
- 參數：`DATA_WIDTH = W_EVENT`、`DEPTH = 8`
- 原始碼：[L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L106-L109)

### `u_priority_arb`（priority_arb）

同時有多個事件時，選出編號最小的事件先處理。

- 輸入來自：`u_reg_fifo`（req）；本層邏輯「本層邏輯」（IDLE 等 4 條）
- 輸出送往：本層邏輯「本層邏輯」（evt_arb_gnt）
- 參數：`WIDTH = W_EVENT`
- 原始碼：[L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L165-L167)

### 本層邏輯「本層邏輯」

事件觸發的 APB 指令序列器：某個事件發生時，自動執行預先寫在 `u_config_ram` 裡的一段 APB 讀寫程式。(1) 事件排程：事件向量先進 `u_reg_fifo`；取出一筆後交給 `u_priority_arb` 依優先權逐一授權，`mask` 累積已服務的事件，全部服務完（且 FSM 閒置）才彈出 FIFO。(2) 指令執行（`evt_state`）：SET_ADDR 以事件編號為位址讀 RAM，得到這個事件程式的起始指標（LD_PTR / JUMP）；LD_CMD 讀一個命令字，其中每 2 bit 是一條指令的 opcode（最多 16 條為一組，`seq` 計數）；每條指令依序讀 APB 位址（LD_ADDR，位址全 1 表示程式結束 → APB_DONE）、資料（LD_DATA）、遮罩（LD_MASK），再發 APB 存取（APB_WAIT 等 `pready`）。opcode 有 WRITE（寫入）、READ（讀回並保存）、POLL（反覆讀，直到 `讀值 & 遮罩 == 資料` 才往下，`cnt` 控制重試）與 NOP。(3) 逾時：FSM 不在 IDLE 的時間超過 `i_timeout` 拍就中止回 IDLE，並記下是哪個事件逾時（`evt_vec_timeout`）；APB 回 `pserr` 時同樣中止並報 `o_error`。

- 輸入來自：`u_priority_arb`（evt_arb_gnt）；`u_reg_fifo`（fifo_dval、fifo_empty）；本模組的輸入埠（i_timeout）；`u_config_ram`（ram_data、ram_data_valid）
- 輸出送往：`u_priority_arb`（IDLE 等 4 條）；`u_reg_fifo`（fifo_rd）；埠 `APB`（APB）；本模組的輸出埠（o_error 等 3 條）；`u_config_ram`（ram_addr 等 4 條）
- 詳細說明：[本層邏輯](ctrl_bus_evt_fsm-logic.md)

## 暫存器

[暫存器位址與欄位](ctrl_bus_evt_fsm-regs.md)：`u_config_ram`，共 1 個暫存器。

## 參考

<details markdown="1"><summary>參數（1）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_EVENT` | `32` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) | [`u_ctrl_bus_evt_fsm`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L271) | `W_EVENT = W_EVENT` |

</details>

<details markdown="1"><summary>連線明細（12）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_priority_arb` | `本層邏輯` | evt_arb_gnt | `evt_arb_gnt` |
| `u_reg_fifo` | `u_priority_arb` | req | `req` |
| `u_reg_fifo` | `本層邏輯` | fifo_dval、fifo_empty | `fifo_dval`、`fifo_empty` |
| `APB（輸入）` | `u_config_ram` | APB | `i_apb_m2s` |
| `其他（輸入）` | `u_reg_fifo` | i_evt_vec | `i_evt_vec` |
| `其他（輸入）` | `本層邏輯` | i_timeout | `i_timeout` |
| `u_config_ram` | `本層邏輯` | ram_data、ram_data_valid | `ram_data`、`ram_data_valid` |
| `本層邏輯` | `u_priority_arb` | IDLE 等 4 條 | `IDLE`、`evt_state`、`fifo_active`、`mask` |
| `本層邏輯` | `u_reg_fifo` | fifo_rd | `fifo_rd` |
| `本層邏輯` | `APB（輸出）` | APB | `o_apb_m2s` |
| `本層邏輯` | `其他（輸出）` | o_error 等 3 條 | `o_error`、`o_evt_vec`、`o_timeout` |
| `本層邏輯` | `u_config_ram` | ram_addr 等 4 條 | `ram_addr`、`ram_rd_en`、`ram_wr_data`、`ram_wr_en` |

</details>

<details markdown="1"><summary>埠（11）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `o_apb_m2s` | 輸出 | `apb_m2s` |
| `i_apb_s2m` | 輸入 | `apb_s2m` |
| `i_evt_vec` | 輸入 | `[W_EVENT-1:0]` |
| `i_timeout` | 輸入 | `[23:0]` |
| `o_timeout` | 輸出 | 1 |
| `o_evt_vec` | 輸出 | `[W_EVENT_IDX-1:0]` |
| `o_error` | 輸出 | 1 |

</details>

被誰使用：[`ctrl_bus_evt_int`](ctrl_bus_evt_int.md)（`u_ctrl_bus_evt_fsm`）
