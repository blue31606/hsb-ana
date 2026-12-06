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

**`i_a_val` 在握手期間的行為**：

- 握手進行中（`a_val_qq = 1`）又來一次 `i_a_val`：`a_reg_q` 被更新，不另外發起握手；B 端維持舊值，直到下一次 `i_a_val`。
- 請求已放下、ack 尚未同步回來（`b2a_ack_sync[1] = 1`）時來一次 `i_a_val`：`a_reg_qq` 被更新，請求在 ack 放下前不會拉高。

在 `s_apb_reg` 中，每個控制暫存器各有一個 `reg_cdc`，`i_a_val` 都接同一個 `reg_wdval`（[s_apb_reg.sv#L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L94)），區塊內任何一個暫存器被寫入時，所有暫存器同時發起握手。

## 運作

多 bit 暫存器值的握手式跨時脈。A 端：`i_a_val` 時把值鎖進 `a_reg_q`；`a_val_qq` 在偵測到新請求（`a_val_q` 上升）時拉起並保持，直到 B 端回來的 ack（`b2a_ack` 經兩級同步）才放開，同時把值固定在 `a_reg_qq`。B 端把 `a_val_qq` 同步三級，看到它時取 `a_reg_qq`（此時已穩定）輸出到 `o_b_reg`，並以 `o_b_val` 通知。值在握手期間不變；握手進行中的新值要等下一次 `i_a_val` 才送出。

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
