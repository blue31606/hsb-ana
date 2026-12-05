# `ctrl_bus_evt_fsm`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](README.md) › [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md) › **`ctrl_bus_evt_fsm`**（`u_ctrl_bus_evt_fsm`）

原始碼：[`fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv)（392 行）。分類：周邊介面。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![ctrl_bus_evt_fsm block view](ctrl_bus_evt_fsm.svg)](ctrl_bus_evt_fsm.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](ctrl_bus_evt_fsm-logic.md) | 事件觸發的 APB 指令序列器：某個事件發生時，自動執行預先寫在 `u_config_ram` 裡的一段 APB 讀寫程式。 |
| [暫存器](ctrl_bus_evt_fsm-regs.md) | `u_config_ram` 的位址與用途；總表 1 個暫存器 |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_config_ram` | [`s_apb_ram`](../lib/s_apb_ram.md) |  | [L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L75-L79) |
| `u_reg_fifo` | [`reg_fifo`](../lib/reg_fifo.md) |  | [L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L106-L109) |
| `u_priority_arb` | [`priority_arb`](../lib/priority_arb.md) |  | [L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L165-L167) |

<details><summary>連線明細</summary>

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

## 埠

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

## 被誰使用

- [`ctrl_bus_evt_int`](ctrl_bus_evt_int.md)：`u_ctrl_bus_evt_fsm`
