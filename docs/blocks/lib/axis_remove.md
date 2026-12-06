# `axis_remove`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`axis_remove`**（`u_vlan_remove`）

## 功能綜觀

從封包固定位置（`BIT_OFFSET`）移除一段資料（例如 VLAN tag），之後的資料往前對齊；被移除的內容另外輸出。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_remove.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv)（426 行）。分類：資料路徑・緩衝。

## 方塊圖

[![axis_remove block view](axis_remove.svg)](axis_remove.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_reg` | [`axis_reg`](axis_reg.md) | 輸出暫存級：移除欄位後的資料、tkeep、tlast 打一拍輸出。 |
| 本層邏輯「本層邏輯」 | — | 從封包固定位置（`BIT_OFFSET`）移除 `REMOVE_WIDTH` bit（例如 VLAN tag）。 |

### `u_axis_reg`（axis_reg）

輸出暫存級：移除欄位後的資料、tkeep、tlast 打一拍輸出。

- 輸入來自：埠 `i_axis_rx_*`（tkeep_*、tlast_* 等 4 組）；本模組的輸入埠（tkeep 等 3 條）；本層邏輯「本層邏輯」（tdata_*）
- 輸出送往：埠 `o_axis_tx_*`（o_axis_tx_*）
- 參數：`DWIDTH = AXI_DWIDTH+W_KEEP+1+W_USER`、`SKID = 1`
- 所在區塊：if（REG）
- 原始碼：[L389](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L389-L392)

### 本層邏輯「本層邏輯」

從封包固定位置（`BIT_OFFSET`）移除 `REMOVE_WIDTH` bit（例如 VLAN tag）。輸入資料經 `R_CYCLES` 級暫存（`r_axis_tdata[]`），輸出每拍依 `data_state` 拼接：移除點之前原樣（`S_REG_FILL`），移除點所在那拍把前段接上後段（`S_REG_FIRST`，封裝型用 `S_REG_FIRST_ENCAP`），之後每拍都是「本拍低位 + 上拍高位」往前補齊（`S_REG_STEADY`），封包結束時可能少一拍（`S_REG_LAST` / `S_REG_EMPTY`）。被移除的內容存在 `r_removed_data` 輸出成 `o_removed_data`（例如取出的 VLAN TCI），未致能時清 0。

- 輸入來自：埠 `i_axis_rx_*`（i_axis_rx_*）
- 輸出送往：本模組的輸出埠（o_removed_data）；`u_axis_reg`（tdata_*）
- 詳細說明：[本層邏輯](axis_remove-logic.md)

## 運作細節

機制專頁：

- [VLAN 移除](axis_remove-vlan.md)：`rx_parser` 用它去掉 byte 12–15 的 VLAN tag…

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `REMOVE_IS_ENCAPSULATED` / `REMOVE_IS_FIRST_CYCLE` / `REMOVE_IS_MULTI_CYCLE`

這組 generate 依移除欄位在資料拍中的位置選擇各狀態的資料拼接方式。相關 localparam：

| localparam | 定義 |
|---|---|
| `REMOVE_IS_EVEN_START` | `BIT_OFFSET == 0`：欄位從某拍的 bit 0 開始 |
| `REMOVE_IS_EVEN_FILL` | `(BIT_OFFSET + REMOVE_WIDTH) % AXI_DWIDTH == 0`：欄位結束於拍邊界 |
| `REMOVE_IS_ENCAPSULATED` | 欄位完全在一拍內且不從 bit 0 開始 |
| `REMOVE_IS_MULTI_CYCLE` | 欄位跨越超過一拍 |
| `REMOVE_IS_FIRST_CYCLE` | `REMOVE_OFFSET < AXI_DWIDTH`：欄位在第一拍 |
| `REMOVE_FITS_IN_FIRST_CYCLE` | 在第一拍且不跨拍 |
| `REMOVE_ENDS_ON_CYCLE_BOUNDARY` | 移除後的剩餘位元剛好對齊拍邊界 |

本組：欄位在第一拍、完全被包住且不跨拍時，`d_reg_fill` 由前一拍去掉欄位後的前後兩段拼成；其他情況直接用暫存的最後一拍。

只有宣告、assign 或 always 的分支：

- `REMOVE_IS_FIRST_CYCLE && REMOVE_IS_ENCAPSULATED && !REMOVE_IS_MULTI_CYCLE`：[L183–L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L183-L185)
- 以上條件都不成立（`else`）：[L185–L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L185-L187)

### `REMOVE_ENDS_ON_CYCLE_BOUNDARY` / `REMOVE_IS_EVEN_START`

穩定狀態（`S_REG_STEADY`）的資料：欄位從 bit 0 開始且結束於拍邊界時直接用輸入；只有結束於拍邊界時用前一拍的剩餘部分；否則把輸入低位與前一拍剩餘部分拼接。

只有宣告、assign 或 always 的分支：

- `REMOVE_ENDS_ON_CYCLE_BOUNDARY && REMOVE_IS_EVEN_START`：[L189–L191](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L189-L191)
- `REMOVE_ENDS_ON_CYCLE_BOUNDARY`：[L191–L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L191-L193)
- 以上條件都不成立（`else`）：[L193–L195](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L193-L195)

### `REMOVE_IS_EVEN_FILL` / `REMOVE_IS_EVEN_START` / `REMOVE_IS_MULTI_CYCLE`

第一拍（`S_REG_FIRST`）的資料：欄位從 bit 0 開始時等同穩定狀態；欄位結束於拍邊界且不跨拍時為 `{輸入接續部分, 前一拍欄位前的位元}`；其他情況用一般的 `d_reg`。

只有宣告、assign 或 always 的分支：

- `REMOVE_IS_EVEN_START`：[L200–L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L200-L202)
- `REMOVE_IS_EVEN_FILL && !REMOVE_IS_MULTI_CYCLE`：[L202–L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L202-L204)
- 以上條件都不成立（`else`）：[L204–L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L204-L206)

### `REMOVE_IS_ENCAPSULATED` / `REMOVE_IS_MULTI_CYCLE`

欄位被包在一拍內且不跨拍時，`S_REG_FIRST_ENCAP` 的資料為 `{輸入低位, 欄位之後的位元, 欄位之前的位元}`；其他情況用一般的 `d_reg`。

只有宣告、assign 或 always 的分支：

- `REMOVE_IS_ENCAPSULATED && !REMOVE_IS_MULTI_CYCLE`：[L208–L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L208-L210)
- 以上條件都不成立（`else`）：[L210–L212](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L210-L212)

### `REMOVE_FITS_IN_FIRST_CYCLE`

欄位在第一拍且不跨拍時，在該拍直接把 `i_axis_rx_tdata[BIT_OFFSET +: REMOVE_WIDTH]` 存入 `r_removed_data`；其他情況逐拍收集被移除的資料。

只有宣告、assign 或 always 的分支：

- `REMOVE_FITS_IN_FIRST_CYCLE`：[L238–L254](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L238-L254)
- 以上條件都不成立（`else`）：[L255–L270](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L255-L270)

### `REG`

`REG = 1` 時輸出再經一級暫存器；`0` 時直接輸出。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `REG` | `u_axis_reg`（axis_reg） | [L382–L410](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L382-L410) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L410–L418](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L410-L418)

設定值：

- `REG` 預設 `1`

## 參考

<details markdown="1"><summary>參數（5）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `REMOVE_OFFSET` | `16` |  |
| `REMOVE_WIDTH` | `32` |  |
| `REG` | `1` |  |
| `W_USER` | `4` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_parser`](../rx_parser/README.md) | [`u_vlan_remove`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L751) | `AXI_DWIDTH = AXI_DWIDTH`、`W_USER = NUM_LS_INST+USER_WIDTH+3+72`、`REMOVE_OFFSET = 96`、`REMOVE_WIDTH = 32` |

</details>

<details markdown="1"><summary>連線明細（9）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i_axis_rx_*（輸入）` | `本層邏輯` | i_axis_rx_* | `i_axis_rx_tdata` |
| `i_axis_rx_*（輸入）` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `i_axis_rx_*（輸入）` | `u_axis_reg` | tkeep_*、tlast_* 等 4 組 | `tkeep`、`tlast`、`tuser`、`tvalid` |
| `其他（輸入）` | `o_axis_tx_*（輸出）` | o_axis_tx_tkeep 等 3 條 | `o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tvalid` |
| `其他（輸入）` | `其他（輸出）` | o_gated_enable | `o_gated_enable` |
| `其他（輸入）` | `u_axis_reg` | tkeep 等 3 條 | `tkeep`、`tlast`、`tvalid` |
| `u_axis_reg` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `本層邏輯` | `其他（輸出）` | o_removed_data | `o_removed_data` |
| `本層邏輯` | `u_axis_reg` | tdata_* | `tdata` |

</details>

<details markdown="1"><summary>埠（17）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_enable` | 輸入 | 1 |
| `o_removed_data` | 輸出 | `[REMOVE_WIDTH-1:0]` |
| `o_gated_enable` | 輸出 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_rx_tkeep` | 輸入 | `[(AXI_DWIDTH/8)-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[(AXI_DWIDTH/8)-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

</details>

被誰使用：[`rx_parser`](../rx_parser/README.md)（`u_vlan_remove`）
