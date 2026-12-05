# `reg_cdc`

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › **`reg_cdc`**（`u_latency_cdc`）

原始碼：[`fpga/nv_hsb_ip/misc/reg_cdc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv)（89 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![reg_cdc block view](reg_cdc.svg)](reg_cdc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](reg_cdc-logic.md) | 多 bit 暫存器值的握手式跨時脈。 |

## 說明

[reg_cdc.sv#L16–L88](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv#L16-L88)：四相握手。

| 步驟 | 時脈域 | 動作 |
|---|---|---|
| 1 | A | `i_a_val` 時把資料存進 `a_reg_q`；下一拍若沒有握手在進行（`!a_val_qq`），把 `a_reg_q` 複製到 `a_reg_qq` 並拉高請求 `a_val_qq` |
| 2 | B | 請求經 3 級同步，上升緣時鎖住 `a_reg_qq`（此時它已穩定），`o_b_val` 拉高一段時間；回 `b2a_ack` |
| 3 | A | ack 經 2 級同步後放下請求 |
| 4 | B | 看到請求放下，放下 ack |

**更新會遺失的情況**（R + I）：`i_a_val` 是單拍脈衝時，

- 握手進行中（`a_val_qq = 1`）又來一次 `i_a_val`：`a_reg_q` 被更新，但不會再發起握手，B 端保留舊值，直到下一次 `i_a_val`。
- 請求剛放下、但 ack 還沒同步回來（`b2a_ack_sync[1] = 1`）時來一次 `i_a_val`：`a_reg_qq` 被更新，但請求被 ack 擋住沒有拉高，同樣不會送到 B 端。

**在 `s_apb_reg` 中的影響（R + M）。** `s_apb_reg` 每個控制暫存器各有一個 `reg_cdc`，但 `i_a_val` 都接同一個 `reg_wdval`（[s_apb_reg.sv#L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L94)、[#L173–L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L173-L185)），它在**同一個區塊的任何一個暫存器**被寫入時都會產生脈衝。所以第一次寫入啟動了所有暫存器的握手，握手結束前第二次寫入**另一個**暫存器，那個暫存器的新值也不會送出（直到下一次寫入）。遺失與否取決於兩次寫入的間隔和兩端時脈比：（[CP-6](../system/issues.md)）

- `apb_switch` 每次 transaction 後進 `DELAY` 數到 10（[apb_switch.sv#L168](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L168)），加上 `REQUESTED`、`penable` 與 `s_apb_reg` 兩級暫存的 `pready`，同一個 master 的連續寫入至少相隔 16 個 APB 時脈。
- `tools/model/reg_cdc_model.py` 照 `reg_cdc` 逐暫存器模擬兩個時脈、掃過 B 端相位：模組時脈 ≥ 8 倍 APB 時需 ≥ 6 拍、相同頻率需 ≥ 10 拍、APB 為模組時脈 2 倍時需 ≥ 16 拍；**模組時脈低於 APB 時脈約 0.48 倍時，16 拍的間隔不夠，會遺失**。
- 板級：10G 板級的 APB 只有 19.53 MHz，所有模組時脈都比它快；PYNQ（APB 50 MHz）與 S10（APB 100 MHz）上，HIF 與 PTP 時脈都高於 0.48 倍 APB。只有 SIF 時脈低於 24 MHz（PYNQ）或 48 MHz（S10）的 SIF 區塊（例如 packetizer、`tx_stream_buffer` 的暫存器）才會觸發；SIF 時脈由板級決定，本 repo 未逐一確認。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `NBITS` | `32` |  |
| `REG_RST_VALUE` | `'0` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`bootp`](../rx_ls_parser/bootp.md) | [`u_ctrl_cdc_apb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L150) | `NBITS = 80`、`REG_RST_VALUE = '0` |
| [`s_apb_reg`](s_apb_reg.md) | [`u_ctrl_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L175) | `REG_RST_VALUE = RST_VAL[i*32+:32]` |
| [`s_apb_reg`](s_apb_reg.md) | [`u_ctrl_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L203) | （全部預設） |
| [`axis_buffer`](axis_buffer.md) | [`u_latency_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L418) | `NBITS = 8`、`REG_RST_VALUE = '0` |
| [`ptp_dly`](../ptp_top/ptp_dly.md) | [`u_ptp_egress_data_cdc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L167) | `NBITS = 52+80+80+PTP_TX_WIDTH+1+1+48+8` |

## 注意事項

### CP-6

**低**｜握手進行中的更新會遺失；`s_apb_reg` 所有控制暫存器共用 `reg_wdval` 觸發，所以連續寫同一區塊的**不同**暫存器也會遺失

- 觸發條件：兩次寫入間隔小於握手時間；`apb_switch` 保證 ≥ 16 個 APB 時脈，只在模組時脈低於約 0.48 倍 APB 時脈時不足（例如 S10 上低於 48 MHz 的 SIF 時脈）
- 確認方法：R + M
- 建議修正：每個暫存器只在自己被寫入時觸發，或改用帶 FIFO 的 CDC

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_a_clk` | 輸入 | 1 |
| `i_a_rst` | 輸入 | 1 |
| `i_a_val` | 輸入 | 1 |
| `i_a_reg` | 輸入 | `[NBITS-1:0]` |
| `i_b_clk` | 輸入 | 1 |
| `i_b_rst` | 輸入 | 1 |
| `o_b_val` | 輸出 | 1 |
| `o_b_reg` | 輸出 | `[NBITS-1:0]` |

## 被誰使用

- [`bootp`](../rx_ls_parser/bootp.md)：`u_ctrl_cdc_apb`
- [`s_apb_reg`](s_apb_reg.md)：`u_ctrl_cdc`、`u_ctrl_cdc`
- [`axis_buffer`](axis_buffer.md)：`u_latency_cdc`
- [`ptp_dly`](../ptp_top/ptp_dly.md)：`u_ptp_egress_data_cdc`
