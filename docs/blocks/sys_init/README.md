# `sys_init`

位置：[`HOLOLINK_top`](../README.md) › **`sys_init`**（`u_sys_init`）

## 功能綜觀

開機時依初始化表寫入暫存器，整個 IP 一份（定義 `N_INIT_REG` 時存在）。`i_init` 上升後啟動 APB master `m_apb_reg`，依序寫入 `N_INIT_REG` 筆位址 / 資料，完成後 `o_done` 拉高。

## 方塊圖

[![sys_init block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_init` | [`m_apb_reg`](../lib/m_apb_reg.md) | APB master：依序取出 `init_addr` / `init_data`… |
| 本層邏輯：本層邏輯 | — | 開機初始化的觸發與完成旗標：`i_init` 的上升沿產生 `init_en`（一旦拉起就保持）… |

### `u_reg_init`（m_apb_reg）

APB master：依序取出 `init_addr` / `init_data`，對每筆發出一次 APB 寫入，全部完成後回報 `init_done`（錯誤時 `init_err`）。

### 本層邏輯：本層邏輯

開機初始化的觸發與完成旗標：`i_init` 的上升沿產生 `init_en`（一旦拉起就保持），啟動 `u_reg_init`（m_apb_reg）依序寫入初始暫存器表；`u_reg_init` 回報 `init_done` 後，`o_done` 被設起並保持到 reset。

## 運作機制

把 `HOLOLINK_def.svh` 的 `init_reg[N_INIT_REG]`（每筆 `{addr[31:0], data[31:0]}`）在 APB reset 釋放後依序寫入。用途是開機時就設定板級 IP（例如 CPNX100 寫 `0x1000_xxxx` 的 PCS 與 `0x2000_xxxx` 的 MAC），不需要 host 介入。沒有定義 `N_INIT_REG` 時，`sys_init_done` 在 reset 後一拍就成立。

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

## 暫存器

[暫存器位址與欄位](sys_init-regs.md)：`u_reg_init`。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_sys_init`）
