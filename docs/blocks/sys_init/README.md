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

| 模組 | 原始碼 | 行數 | 分析深度 |
|---|---|---|---|
| `reset_gen` | [`reset_gen/reset_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv) | 113 | 逐行 |
| `sys_init` | [`sys_init/sys_init.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv) | 107 | 逐行（`m_apb_reg` 見 [apb.md](../lib/apb_switch.md)） |
| `eeprom_info` | [`sys_init/eeprom_info.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv) | 429 | 逐行 |
| `glb_ctrl_top` | [`glb_ctrl/glb_ctrl_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv) | 131 | 逐行 |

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

## 注意事項

1. **EEPROM 不存在或沒有回應時，MAC 變成 I2C 資料緩衝區 RAM 的初始內容。** I2C 控制器在位址 byte 收到 NACK 時直接 `I2C_PERI_NACK → I2C_DONE`（[i2c_ctrl_fsm.sv#L288–L289](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L288-L289)），不會進 `I2C_READ`，所以 `rd_data_valid`（[L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L213)）不會寫入資料緩衝區。`eeprom_info` 只輪詢 `status[0]` busy（[eeprom_info.sv#L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L206)），不看 `status[3]` NACK，之後照常讀 `0x0300_0304` / `0x0300_0308` 並覆寫 `mac_addr`（[L388–L402](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L388-L402)）。這兩個 word 只有 I2C 讀取會寫入（`eeprom_info` 自己只寫 word 0 的 EEPROM 位址），而 `dp_ram` 沒有 reset 也沒有初始化：（[PE-7](../system/issues.md)）
   - 冷開機：FPGA block RAM 的上電內容，多數 FPGA 是 0，MAC 變成 `00:00:00:00:00:00`。
   - 軟體 reset 後再跑一次：host 之前 I2C 讀取留下的資料。
   - 模擬：`X`。

   無論哪一種，都**不會**保留 reset 值 `CA:FE:C0:FF:EE:00`（R）。多塊沒有 EEPROM 的板子會拿到相同的 MAC。
2. EEPROM CRC 的檢查方式與寫入工具不一致，而且結果沒有被使用（見上）。（[PE-8](../system/issues.md)）
3. 軟體 reset 期間 APB、HIF、PTP、SIF 全部 reset，BOOTP 取得的 IP 也會遺失，host 必須重新 enumeration。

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
