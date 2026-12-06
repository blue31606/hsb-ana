# `sys_init`

位置：[`HOLOLINK_top`](../README.md) › **`sys_init`**（`u_sys_init`）

## 功能綜觀

開機時依初始化表寫入暫存器，整個 IP 一份（定義 `N_INIT_REG` 時存在）。`i_init` 上升後啟動 APB master `m_apb_reg`，依序寫入 `N_INIT_REG` 筆位址 / 資料，完成後 `o_done` 拉高。

原始碼：[`fpga/nv_hsb_ip/sys_init/sys_init.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv)（108 行）。分類：控制・暫存器（APB）。

## 方塊圖

[![sys_init block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_init` | [`m_apb_reg`](../lib/m_apb_reg.md) | APB master：依序取出 `init_addr` / `init_data`… |
| 本層邏輯「本層邏輯」 | — | 開機初始化的觸發與完成旗標：`i_init` 的上升沿產生 `init_en`（一旦拉起就保持）… |

### `u_reg_init`（m_apb_reg）

APB master：依序取出 `init_addr` / `init_data`，對每筆發出一次 APB 寫入，全部完成後回報 `init_done`（錯誤時 `init_err`）。

- 輸入來自：本模組的輸入埠（init_addr、init_data）；本層邏輯「本層邏輯」（init_en）
- 輸出送往：本層邏輯「本層邏輯」（init_done、init_err）；埠 `APB`（APB）
- 參數：`N_DELAY = 32`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L71-L74)

### 本層邏輯「本層邏輯」

開機初始化的觸發與完成旗標：`i_init` 的上升沿產生 `init_en`（一旦拉起就保持），啟動 `u_reg_init`（m_apb_reg）依序寫入初始暫存器表；`u_reg_init` 回報 `init_done` 後，`o_done` 被設起並保持到 reset。

- 輸入來自：本模組的輸入埠（i_init）；`u_reg_init`（init_done、init_err）
- 輸出送往：`u_reg_init`（init_en）；本模組的輸出埠（o_done）
- 詳細說明：[本層邏輯](sys_init-logic.md)

## 運作細節

| 模組 | 原始碼 | 行數 |
|---|---|---|
| `reset_gen` | [`reset_gen/reset_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv) | 113 |
| `sys_init` | [`sys_init/sys_init.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv) | 107 |
| `eeprom_info` | [`sys_init/eeprom_info.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv) | 429 |
| `glb_ctrl_top` | [`glb_ctrl/glb_ctrl_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv) | 131 |

### 開機流程

```mermaid
sequenceDiagram
  participant B as 板級
  participant R as reset_gen
  participant S as sys_init
  participant E as eeprom_info
  participant T as HOLOLINK_top
  participant H as Host 路徑
  B->>R: i_sys_rst 釋放
  R->>S: o_apb_rst 釋放（各時脈域各自同步）
  S->>S: m_apb[1]：依序寫 init_reg[0..N_INIT_REG-1]，每筆間隔 32 拍
  S->>E: sys_init_done
  E->>E: m_apb[2]：設定 I2C、讀 EEPROM 0x50（每次 32 byte，共 8 次），算 CRC
  E->>T: eeprom_dval、MAC、IP、board 版本、SN
  T->>T: init_done = eeprom_dval_r && sys_init_done
  T->>H: rx_parser 開始收包、bootp 開始宣告
```

### `sys_init`

把 `HOLOLINK_def.svh` 的 `init_reg[N_INIT_REG]`（每筆 `{addr[31:0], data[31:0]}`）在 APB reset 釋放後依序寫入。用途是開機時就設定板級 IP（例如 CPNX100 寫 `0x1000_xxxx` 的 PCS 與 `0x2000_xxxx` 的 MAC），不需要 host 介入。沒有定義 `N_INIT_REG` 時，`sys_init_done` 在 reset 後一拍就成立。

## 暫存器

[暫存器位址與欄位](sys_init-regs.md)：`u_reg_init`。

## 參考

<details markdown="1"><summary>參數（4）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `32` |  |
| `W_ADDR` | `32` |  |
| `N_REG` | `1` |  |
| `W_INIT` | `W_DATA + W_ADDR` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_sys_init`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L541) | `N_REG = `N_INIT_REG` |

</details>

<details markdown="1"><summary>連線明細（6）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | i_init | `i_init` |
| `其他（輸入）` | `u_reg_init` | init_addr、init_data | `init_addr`、`init_data` |
| `u_reg_init` | `本層邏輯` | init_done、init_err | `init_done`、`init_err` |
| `u_reg_init` | `APB（輸出）` | APB | `o_apb_m2s` |
| `本層邏輯` | `u_reg_init` | init_en | `init_en` |
| `本層邏輯` | `其他（輸出）` | o_done | `o_done` |

</details>

<details markdown="1"><summary>埠（7）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_init` | 輸入 | 1 |
| `i_init_reg` | 輸入 | `[W_INIT-1:0]` |
| `o_done` | 輸出 | 1 |
| `o_apb_m2s` | 輸出 | `apb_m2s` |
| `i_apb_s2m` | 輸入 | `apb_s2m` |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`u_sys_init`）
