# `axis_arb`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › **`axis_arb`**（`u_inp_axis_arb`）

## 功能綜觀

AXIS 封包仲裁器：多路輸入以封包為單位仲裁成一路輸出，並帶出來源索引。仲裁方式由 `ARB_TYPE` 選擇輪流或優先權；每一路可選擇加輸入暫存。

## 方塊圖

[![axis_arb block view](axis_arb.svg)](axis_arb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_in_axis_reg` | [`axis_reg`](axis_reg.md) | 兩種用途、同名的 `axis_reg`：在輸入端，`REG[i] = 1` 時第 i 個輸入的暫存級 |
| `axis_arb` | [`rrarb`](rrarb.md) | 仲裁器本體：`ARB_TYPE = "ROUND_ROBIN"` 時為 `rrarb`（輪流）… |
| `axis_arb` | [`priority_arb`](priority_arb.md) | 仲裁器本體：`ARB_TYPE = "ROUND_ROBIN"` 時為 `rrarb`（輪流）… |
| `u_in_axis_reg` | [`axis_reg`](axis_reg.md) | 兩種用途、同名的 `axis_reg`：在輸入端，`REG[i] = 1` 時第 i 個輸入的暫存級 |
| 本層邏輯：本層邏輯 | — | `pkt_active` 記住「目前得到授權的輸入正在送一個封包」… |

### `u_in_axis_reg`（axis_reg）

兩種用途、同名的 `axis_reg`：在輸入端，`REG[i] = 1` 時第 i 個輸入的暫存級；在輸出端，仲裁結果（資料與來源索引）的暫存級。

### `axis_arb`（rrarb）

仲裁器本體：`ARB_TYPE = "ROUND_ROBIN"` 時為 `rrarb`（輪流），否則為 `priority_arb`（編號小者優先）；封包進行中保持授權。

### `axis_arb`（priority_arb）

仲裁器本體：`ARB_TYPE = "ROUND_ROBIN"` 時為 `rrarb`（輪流），否則為 `priority_arb`（編號小者優先）；封包進行中保持授權。

### `u_in_axis_reg`（axis_reg）

兩種用途、同名的 `axis_reg`：在輸入端，`REG[i] = 1` 時第 i 個輸入的暫存級；在輸出端，仲裁結果（資料與來源索引）的暫存級。

### 本層邏輯：本層邏輯

`pkt_active` 記住「目前得到授權的輸入正在送一個封包」：授權輸入（`gnt_idx`）有 `tvalid` 就設 1，看到同一輸入的 `tlast` 就清 0。這個旗標送回仲裁器（rrarb / priority_arb）當 idle 的反相，讓授權在封包中途不會被換掉——仲裁以封包為單位，而不是以 beat 為單位。

## 運作機制

各機制的說明頁：

- [封包仲裁](axis_arb-arb.md)：每一路可選一級輸入暫存，`pkt_active` 讓仲裁器只在封包之間換人，選中的那一路經輸出 skid 暫存送出，並帶出來源 index。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `REG`

`REG[i] = 1` 時第 i 個輸入先經 `axis_reg`（`SKID[i]` 決定是否有 skid buffer）再進仲裁；`REG[i] = 0` 時直接連線。

| 條件 | 產生的子區塊 |
|---|---|
| `REG[i]` | `u_in_axis_reg`（axis_reg） |

只改變本模組自己邏輯的條件：以上條件都不成立（`else`）。

設定值：

- `REG` 預設 `'1`

### `ARB_TYPE`

| 值 | RTL 行為 |
|---|---|
| `"ROUND_ROBIN"` | 產生 `rrarb`：輪流授權，`gnt_idx` 由仲裁器直接輸出。 |
| 其他（如 `"PRIORITY"`） | 產生 `priority_arb`：編號小的輸入優先；`gnt_idx` 由 one-hot `gnt` 轉換成索引。 |

兩種仲裁器都在封包進行中（`pkt_active`）保持授權，直到 tlast；`STICKY_EN` 傳給兩者。

| 條件 | 產生的子區塊 |
|---|---|
| `ARB_TYPE == "ROUND_ROBIN"` | `axis_arb`（rrarb） |
| 以上條件都不成立（`else`） | `axis_arb`（priority_arb） |

設定值：

- `ARB_TYPE` 預設 `"ROUND_ROBIN"`
- `eth_pkt` 的 `u_data_cmd_arb` 傳入 `"PRIORITY"`
- `rx_ls_parser` 的 `u_inp_axis_arb` 傳入 `"ROUND_ROBIN"`
- `rx_ls_parser` 的 `u_out_axis_arb` 傳入 `"ROUND_ROBIN"`

## 相關

被誰使用：[`eth_pkt`](../eth_pkt/README.md)（`u_data_cmd_arb`）；[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_inp_axis_arb`、`u_out_axis_arb`）
