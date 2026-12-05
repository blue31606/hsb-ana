# `m_apb_reg`

位置：[`HOLOLINK_top`](../README.md) › [`sys_init`](../sys_init/README.md) › **`m_apb_reg`**（`u_reg_init`）

原始碼：[`fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv)（170 行）。分類：控制・暫存器（APB）。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![m_apb_reg block view](m_apb_reg.svg)](m_apb_reg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](m_apb_reg-logic.md) | APB 主端序列器：啟動後依序發出 `N_REG` 筆 APB 存取（位址 / 資料 / 讀寫取自 `i_addr`、`i_data`、… |

## 說明

### `m_apb_reg`

[m_apb_reg.sv#L16–L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L16-L169)：`sys_init` 用的 APB master。`i_init` 上升緣（或 `N_DELAY` 計數到 1）時啟動，依序執行 `N_REG` 筆 `{addr, data, wren}`，每筆完成後等 `N_DELAY` 拍。`pserr` 只被記錄，不會中止序列；讀回值存在 `reg_rdbk` 但沒有輸出。

## 運作

APB 主端序列器：啟動後依序發出 `N_REG` 筆 APB 存取（位址 / 資料 / 讀寫取自 `i_addr`、`i_data`、`i_wren` 陣列）。啟動條件 `init_en`：上電後倒數 `N_DELAY` 拍自動觸發（`i_init_en` 為 0 時），或 `i_init` 上升沿手動觸發。狀態機 IDLE → SEQ_START（拉 `psel`，下一拍 `penable`，等 `pready`）→ 記下這筆的位址與讀回值（`reg_addr` / `reg_rdbk`）→ SEQ_WAIT 等 `N_DELAY` 拍 → 下一筆；最後一筆完成時回 IDLE 並拉 `o_done`。`o_err` 記錄回應中的 `pserr`。用在 `sys_init` 開機時寫一串初始暫存器。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_REG` | `1` | Number of registers in this sequence |
| `N_DELAY` | `0` | Number of clock cycle delay in between sequence, 1-255. 0: i_init triggered delay only |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`sys_init`](../sys_init/README.md) | [`u_reg_init`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L74) | `N_REG = N_REG`、`N_DELAY = 32` |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_data` | 輸入 | `[W_DATA-1:0]` |
| `i_addr` | 輸入 | `[W_ADDR-1:0]` |
| `i_wren` | 輸入 | `[N_REG-1:0]` |
| `i_init` | 輸入 | 1 |
| `i_init_en` | 輸入 | 1 |
| `o_done` | 輸出 | 1 |
| `o_ready` | 輸出 | 1 |
| `o_data` | 輸出 | `[W_DATA-1:0]` |
| `o_addr` | 輸出 | `[W_ADDR-1:0]` |
| `o_err` | 輸出 | 1 |
| `o_apb_m2s` | 輸出 | `apb_m2s` |
| `i_apb_s2m` | 輸入 | `apb_s2m` |

## 被誰使用

- [`sys_init`](../sys_init/README.md)：`u_reg_init`
