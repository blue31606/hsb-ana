# `sys_init`

位置：[`HOLOLINK_top`](../README.md) › **`sys_init`**（`u_sys_init`）

原始碼：[`fpga/nv_hsb_ip/sys_init/sys_init.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv)（108 行）。分類：控制・暫存器（APB）。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![sys_init block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](sys_init-logic.md) | 開機初始化的觸發與完成旗標：`i_init` 的上升沿產生 `init_en`（一旦拉起就保持）… |
| [暫存器](sys_init-regs.md) | `u_reg_init` 的位址與用途 |

## 說明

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

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `32` |  |
| `W_ADDR` | `32` |  |
| `N_REG` | `1` |  |
| `W_INIT` | `W_DATA + W_ADDR` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_sys_init`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L541) | `N_REG = `N_INIT_REG` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_reg_init` | [`m_apb_reg`](../lib/m_apb_reg.md) |  | [L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L71-L74) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | i_init | `i_init` |
| `其他（輸入）` | `u_reg_init` | init_addr、init_data | `init_addr`、`init_data` |
| `u_reg_init` | `本層邏輯` | init_done、init_err | `init_done`、`init_err` |
| `u_reg_init` | `APB（輸出）` | APB | `o_apb_m2s` |
| `本層邏輯` | `u_reg_init` | init_en | `init_en` |
| `本層邏輯` | `其他（輸出）` | o_done | `o_done` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_init` | 輸入 | 1 |
| `i_init_reg` | 輸入 | `[W_INIT-1:0]` |
| `o_done` | 輸出 | 1 |
| `o_apb_m2s` | 輸出 | `apb_m2s` |
| `i_apb_s2m` | 輸入 | `apb_s2m` |

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_sys_init`
