# `i2c_ctrl_fsm`

位置：[`HOLOLINK_top`](../README.md) › **`i2c_ctrl_fsm`**（`i2c_ctrl_inst`）

## 功能綜觀

I2C 主控制器（定義 `I2C_INST` 時存在）。軟體在資料緩衝寫好一筆交易（裝置位址、寫入 byte 數、讀取 byte 數）後啟動，本模組把交易拆成一連串 byte 命令交給 `i2c` byte 層執行，讀回的資料寫回緩衝；完成時送出事件。

原始碼：[`fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv)（379 行）。分類：周邊介面。

## 方塊圖

[![i2c_ctrl_fsm block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | I2C 控制器的 APB 暫存器：除頻值、裝置位址、讀寫長度等設定，以及忙碌 / 完成 / NACK 狀態。 |
| `data_buffer` | [`dp_ram`](../lib/dp_ram.md) | 資料緩衝 RAM：APB 寫入要送出的資料，I2C 讀回的資料也寫回這裡供 APB 讀取。 |
| `i2c_ctrl_byte_inst` | [`i2c`](i2c.md) | I2C byte 層：產生 START / STOP、逐位元收送一個 byte 與 ACK… |
| 本層邏輯「本層邏輯」 | — | I2C 交易層：把軟體寫在 data buffer 裡的一筆交易（裝置位址、要寫的 byte 數、要讀的 byte 數）拆成一連串 byte… |

### `u_reg_map`（s_apb_reg）

I2C 控制器的 APB 暫存器：除頻值、裝置位址、讀寫長度等設定，以及忙碌 / 完成 / NACK 狀態。

- 輸入來自：埠 `APB`（APB）；`i2c_ctrl_byte_inst`（stat_reg）
- 輸出送往：`i2c_ctrl_byte_inst`（din 等 3 條）；本模組的輸出埠（o_bus_en）
- 參數：`N_CTRL = 6`、`N_STAT = 1`、`W_OFST = w_ofst`、`SAME_CLK = 1`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L59-L65)

### `data_buffer`（dp_ram）

資料緩衝 RAM：APB 寫入要送出的資料，I2C 讀回的資料也寫回這裡供 APB 讀取。

- 輸入來自：本層邏輯「本層邏輯」（db_addr 等 3 條）
- 輸出送往：`i2c_ctrl_byte_inst`（din）
- 參數：`DATA_WIDTH = 32`、`RAM_TYPE = "SIMPLE"`、`MEM_STYLE = "BLOCK"`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L192-L197)

### `i2c_ctrl_byte_inst`（i2c）

I2C byte 層：產生 START / STOP、逐位元收送一個 byte 與 ACK，驅動 SCL / SDA 的 open-drain 致能。

- 輸入來自：`u_reg_map`（din 等 3 條）；`data_buffer`（din）；本模組的輸入埠（scl_i、sda_i）；本層邏輯「本層邏輯」（ack_in 等 4 條）
- 輸出送往：本層邏輯「本層邏輯」（ack_out 等 3 條）；本模組的輸出埠（o_data 等 4 條）；`u_reg_map`（stat_reg）
- 原始碼：[L241](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L241)

### 本層邏輯「本層邏輯」

I2C 交易層：把軟體寫在 data buffer 裡的一筆交易（裝置位址、要寫的 byte 數、要讀的 byte 數）拆成一連串 byte 命令交給 `i2c_ctrl_byte_inst`。`ctrl_reg[0][0]` 且 `i_start` 時開始：先送裝置位址（10 bit 位址多一個 `I2C_10b_DEV_ADDR`），寫 `num_wr_bytes` 個 byte；若還要讀，送 repeated start + 位址（`I2C_RS_DEV_ADDR`），再讀 `num_rd_bytes` 個 byte，最後一個讀取 byte 回 NACK（`ack_in`）並送 STOP。狀態只在 byte 層回報完成（`ack_rise`）時前進；寫入時從端 NACK 進 `I2C_PERI_NACK` 記錄錯誤並結束，arbitration lost 直接到 DONE。可連續做 `num_trans` 筆交易。讀回的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`）；交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 讀寫。`o_busy` 同時放在狀態暫存器 bit 0。

- 輸入來自：`i2c_ctrl_byte_inst`（ack_out 等 3 條）；本模組的輸入埠（i_start）
- 輸出送往：`i2c_ctrl_byte_inst`（ack_in 等 4 條）；`data_buffer`（db_addr 等 3 條）；本模組的輸出埠（o_busy）
- 詳細說明：[本層邏輯](i2c_ctrl_fsm-logic.md)

## 運作細節

### I2C

| Offset | 位元 | 說明 |
|---|---|---|
| 0x00 | `[0]` | start |
| | `[1]` | 10-bit 位址 |
| | `[25:16]` | 裝置位址 |
| 0x04 | `[log2(N):0]` | `bus_en`：選擇匯流排 |
| 0x08 | `[15:0]` / `[31:16]` | 寫入 byte 數 / 讀取 byte 數 |
| 0x0C | `[15:0]` | `clk_cnt`：SCL 分頻 |
| 0x10 | | SCL stretch 逾時（reset `0x004C_4B40` = 5,000,000） |
| 0x14 | `[7:0]` | `num_trans` |
| 0x80 | `[0]` busy、`[2]` arbitration lost、`[3]` NACK、`[4]` done | 狀態 |
| 0x100– | | 資料緩衝：先寫入要送出的 byte，交易後讀回收到的 byte |

一次交易：送裝置位址（寫）→ 寫 `num_wr_bytes` → 若 `num_rd_bytes > 0`，repeated start 送裝置位址（讀）→ 讀 `num_rd_bytes`。host 軟體常數：`I2C_REG_BUS_EN = 4`、`I2C_REG_NUM_BYTES = 8`、`I2C_REG_CLK_CNT = 0xC`、`I2C_REG_STATUS = 0x80`、`I2C_REG_DATA_BUFFER = 0x100`。

`eeprom_info` 開機時也用這組暫存器讀 EEPROM（裝置位址 0x50），見 [boot_and_reset.md](../sys_init/README.md)。

#### I2C 交易狀態機（`i2c_ctrl_fsm`）

[i2c_ctrl_fsm.sv#L125–L136](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L125-L136)、[i2c_ctrl_fsm.sv#L286–L367](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L286-L367)：

```mermaid
stateDiagram-v2
  [*] --> IDLE
  IDLE --> DEV_ADDR: start、wr > 0（10-bit 先經 10b_DEV_ADDR）
  IDLE --> RS_DEV_ADDR: start、wr = 0（10-bit 先經 RS_10b_DEV_ADDR）
  DEV_ADDR --> WRITE
  WRITE --> RS_DEV_ADDR: 寫完、rd > 0
  WRITE --> DONE: 寫完、rd = 0
  RS_DEV_ADDR --> READ
  READ --> DONE: 讀完（最後一個 byte 回 NACK）
  WRITE --> PERI_NACK: 對方 NACK
  DEV_ADDR --> PERI_NACK: 對方 NACK
  PERI_NACK --> DONE
  DONE --> IDLE: 還有 num_trans，或 start 已清 0
```

| 項目 | 行為 | 原始碼 |
|---|---|---|
| 啟動條件 | `ctrl[0] = 1` 且 `cmd_valid`；`num_trans ≠ 0` 時要求 `num_wr_bytes ≥ num_rd_bytes` | [i2c_ctrl_fsm.sv#L278](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L278)、[i2c_ctrl_fsm.sv#L293–L298](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L293-L298) |
| 狀態前進 | 位元引擎每完成一個 byte（`cmd_ack` 上升緣）前進一次 | [i2c_ctrl_fsm.sv#L353–L354](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L353-L354) |
| 對方 NACK | 寫入階段收到 NACK → `PERI_NACK` → STOP，`status[3]` | [i2c_ctrl_fsm.sv#L288–L290](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L288-L290) |
| 讀取 | 最後一個 byte 回 NACK（`ack_in`），之後 STOP | [i2c_ctrl_fsm.sv#L369–L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L369-L370) |
| 資料緩衝 | 128 word（512 byte）BRAM。寫入資料從 byte 0 依序取出；**讀回的資料也從 byte 0 寫回**，覆蓋原本的寫入資料 | [i2c_ctrl_fsm.sv#L161–L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L161-L216) |
| `num_trans` | 一次啟動執行多筆相同格式的交易，緩衝指標不歸 0，依序使用後面的 byte | [i2c_ctrl_fsm.sv#L357–L365](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L357-L365) |
| busy 期間讀緩衝 | 讀回 0 | [i2c_ctrl_fsm.sv#L215](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L215) |

**位元引擎**（`i2c.sv`，[i2c.sv#L148–L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L148-L187)）：每個 SCL 週期分 4 個相位（`pcnt`），每個相位約 `clk_cnt / 2` 個 APB 時脈，所以

```
f_SCL ≈ f_APB / (2 × clk_cnt)
```

host 軟體固定寫 `clk_cnt = 0x19`（註解「400 kHz」，`hololink.cpp` `set_i2c_clock()`）。以 CPNX100 的 APB 19.53 MHz 計算是 390 kHz，與註解一致。這個值沒有依板級調整；0x10 的 stretch 逾時 reset 值同樣以 APB 週期計，在 PYNQ / S10 從 256 ms 變成 100 ms / 50 ms。對方拉低 SCL（clock stretching）時分頻計數暫停。

**逾時**（[i2c.sv#L126](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L126)、[i2c.sv#L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv#L179)）：交易中 SDA 低、SCL 低或位元組傳送中，`timeout_cnt` 都會累加；到達 0x10 的值（預設 5,000,000 個 APB 時脈 ≈ 256 ms）時設 `al`，FSM 直接回 `IDLE` / `DONE`。**`status[2]`「arbitration lost」實際上是這個逾時**，RTL 沒有多 master 仲裁偵測。

## 暫存器

[暫存器位址與欄位](i2c_ctrl_fsm-regs.md)：`u_reg_map`，共 8 個暫存器。

## 參考

<details markdown="1"><summary>參數（2）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `NUM_INST` | `1` |  |
| `RAM_DEPTH` | `128` |  |

</details>

<details markdown="1"><summary>連線明細（12）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i2c_ctrl_byte_inst` | `本層邏輯` | ack_out 等 3 條 | `ack_out`、`i2c_al`、`i2c_busy` |
| `i2c_ctrl_byte_inst` | `其他（輸出）` | o_data 等 4 條 | `o_data`、`o_data_valid`、`scl_o`、`sda_o` |
| `u_reg_map` | `i2c_ctrl_byte_inst` | din 等 3 條 | `din`、`i2c_scl_timeout`、`start` |
| `u_reg_map` | `其他（輸出）` | o_bus_en | `o_bus_en` |
| `data_buffer` | `i2c_ctrl_byte_inst` | din | `din` |
| `APB（輸入）` | `u_reg_map` | APB | `ctrl_apb_m2s` |
| `其他（輸入）` | `本層邏輯` | i_start | `i_start` |
| `i2c_ctrl_byte_inst` | `u_reg_map` | stat_reg | `stat_reg` |
| `其他（輸入）` | `i2c_ctrl_byte_inst` | scl_i、sda_i | `scl_i`、`sda_i` |
| `本層邏輯` | `i2c_ctrl_byte_inst` | ack_in 等 4 條 | `ack_in`、`read`、`stop`、`write` |
| `本層邏輯` | `data_buffer` | db_addr 等 3 條 | `db_addr`、`db_wr_data`、`db_wr_en` |
| `本層邏輯` | `其他（輸出）` | o_busy | `o_busy` |

</details>

<details markdown="1"><summary>埠（13）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `o_busy` | 輸出 | 1 |
| `o_bus_en` | 輸出 | `[$clog2(NUM_INST)-1:0]` |
| `i_start` | 輸入 | 1 |
| `o_data` | 輸出 | `[7:0]` |
| `o_data_valid` | 輸出 | 1 |
| `scl_i` | 輸入 | 1 |
| `scl_o` | 輸出 | 1 |
| `sda_i` | 輸入 | 1 |
| `sda_o` | 輸出 | 1 |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`i2c_ctrl_inst`）
