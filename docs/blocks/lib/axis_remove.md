# `axis_remove`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`axis_remove`**（`u_vlan_remove`）

## 功能綜觀

**從封包固定位置（`BIT_OFFSET`）移除一段資料（例如 VLAN tag），之後的資料往前對齊；被移除的內容另外輸出。**

## 方塊圖

[![axis_remove block view](axis_remove.svg)](axis_remove.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

### `u_axis_reg`（[`axis_reg`](axis_reg.md)）

**輸出暫存級：移除欄位後的資料、tkeep、tlast 打一拍輸出。**

### 本層邏輯：本層邏輯

**從封包固定位置（`BIT_OFFSET`）移除 `REMOVE_WIDTH` bit（例如 VLAN tag）。**

- **輸入資料經 `R_CYCLES` 級暫存（`r_axis_tdata[]`）**，輸出每拍依 `data_state` 拼接：移除點之前原樣（`S_REG_FILL`），移除點所在那拍把前段接上後段（`S_REG_FIRST`，封裝型用 `S_REG_FIRST_ENCAP`），之後每拍都是「本拍低位 + 上拍高位」往前補齊（`S_REG_STEADY`），封包結束時可能少一拍（`S_REG_LAST` / `S_REG_EMPTY`）。
- 被移除的內容存在 `r_removed_data` 輸出成 `o_removed_data`（例如取出的 VLAN TCI），未致能時清 0。

## 運作機制

各機制的說明頁：

- [VLAN 移除](axis_remove-vlan.md)：`rx_parser` 用它去掉 byte 12–15 的 VLAN tag…

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>6 組條件：REMOVE_IS_ENCAPSULATED / REMOVE_IS_FIRST_CYCLE / REMOVE_IS_MULTI_CYCLE、REMOVE_ENDS_ON_CYCLE_BOUNDARY / REMOVE_IS_EVEN_START、REMOVE_IS_EVEN_FILL / REMOVE_IS_EVEN_START / REMOVE_IS_MULTI_CYCLE、REMOVE_IS_ENCAPSULATED / REMOVE_IS_MULTI_CYCLE、REMOVE_FITS_IN_FIRST_CYCLE、REG</summary>

### `REMOVE_IS_ENCAPSULATED` / `REMOVE_IS_FIRST_CYCLE` / `REMOVE_IS_MULTI_CYCLE`

**這組 generate 依移除欄位在資料拍中的位置選擇各狀態的資料拼接方式。** 相關 localparam：

| localparam | 定義 |
|---|---|
| `REMOVE_IS_EVEN_START` | `BIT_OFFSET == 0`：欄位從某拍的 bit 0 開始 |
| `REMOVE_IS_EVEN_FILL` | `(BIT_OFFSET + REMOVE_WIDTH) % AXI_DWIDTH == 0`：欄位結束於拍邊界 |
| `REMOVE_IS_ENCAPSULATED` | 欄位完全在一拍內且不從 bit 0 開始 |
| `REMOVE_IS_MULTI_CYCLE` | 欄位跨越超過一拍 |
| `REMOVE_IS_FIRST_CYCLE` | `REMOVE_OFFSET < AXI_DWIDTH`：欄位在第一拍 |
| `REMOVE_FITS_IN_FIRST_CYCLE` | 在第一拍且不跨拍 |
| `REMOVE_ENDS_ON_CYCLE_BOUNDARY` | 移除後的剩餘位元剛好對齊拍邊界 |

**本組**：欄位在第一拍、完全被包住且不跨拍時，`d_reg_fill` 由前一拍去掉欄位後的前後兩段拼成；其他情況直接用暫存的最後一拍。

**只改變本模組自己邏輯的條件**：`REMOVE_IS_FIRST_CYCLE && REMOVE_IS_ENCAPSULATED && !REMOVE_IS_MULTI_CYCLE`、以上條件都不成立（`else`）。

### `REMOVE_ENDS_ON_CYCLE_BOUNDARY` / `REMOVE_IS_EVEN_START`

**穩定狀態（`S_REG_STEADY`）的資料**：欄位從 bit 0 開始且結束於拍邊界時直接用輸入；只有結束於拍邊界時用前一拍的剩餘部分；否則把輸入低位與前一拍剩餘部分拼接。

**只改變本模組自己邏輯的條件**：`REMOVE_ENDS_ON_CYCLE_BOUNDARY && REMOVE_IS_EVEN_START`、`REMOVE_ENDS_ON_CYCLE_BOUNDARY`、以上條件都不成立（`else`）。

### `REMOVE_IS_EVEN_FILL` / `REMOVE_IS_EVEN_START` / `REMOVE_IS_MULTI_CYCLE`

**第一拍（`S_REG_FIRST`）的資料**：欄位從 bit 0 開始時等同穩定狀態；欄位結束於拍邊界且不跨拍時為 `{輸入接續部分, 前一拍欄位前的位元}`；其他情況用一般的 `d_reg`。

**只改變本模組自己邏輯的條件**：`REMOVE_IS_EVEN_START`、`REMOVE_IS_EVEN_FILL && !REMOVE_IS_MULTI_CYCLE`、以上條件都不成立（`else`）。

### `REMOVE_IS_ENCAPSULATED` / `REMOVE_IS_MULTI_CYCLE`

欄位被包在一拍內且不跨拍時，`S_REG_FIRST_ENCAP` 的資料為 `{輸入低位, 欄位之後的位元, 欄位之前的位元}`；其他情況用一般的 `d_reg`。

**只改變本模組自己邏輯的條件**：`REMOVE_IS_ENCAPSULATED && !REMOVE_IS_MULTI_CYCLE`、以上條件都不成立（`else`）。

### `REMOVE_FITS_IN_FIRST_CYCLE`

欄位在第一拍且不跨拍時，在該拍直接把 `i_axis_rx_tdata[BIT_OFFSET +: REMOVE_WIDTH]` 存入 `r_removed_data`；其他情況逐拍收集被移除的資料。

**只改變本模組自己邏輯的條件**：`REMOVE_FITS_IN_FIRST_CYCLE`、以上條件都不成立（`else`）。

### `REG`

`REG = 1` 時輸出再經一級暫存器；`0` 時直接輸出。

| 條件 | 產生的子區塊 |
|---|---|
| `REG` | `u_axis_reg`（axis_reg） |

**只改變本模組自己邏輯的條件**：以上條件都不成立（`else`）。

設定值：

- `REG` 預設 `1`

</details>

## 相關

被誰使用：[`rx_parser`](../rx_parser/README.md)（`u_vlan_remove`）
