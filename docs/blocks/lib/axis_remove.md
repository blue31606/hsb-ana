# `axis_remove`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`axis_remove`**（`u_vlan_remove`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_remove.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv)（426 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_remove block view](axis_remove.svg)](axis_remove.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [VLAN 移除](axis_remove-vlan.md) | `rx_parser` 用它去掉 byte 12–15 的 VLAN tag… |
| [本層邏輯](axis_remove-logic.md) | 從封包固定位置（`BIT_OFFSET`）移除 `REMOVE_WIDTH` bit（例如 VLAN tag）。 |

## 運作

從封包固定位置（`BIT_OFFSET`）移除 `REMOVE_WIDTH` bit（例如 VLAN tag）。輸入資料經 `R_CYCLES` 級暫存（`r_axis_tdata[]`），輸出每拍依 `data_state` 拼接：移除點之前原樣（`S_REG_FILL`），移除點所在那拍把前段接上後段（`S_REG_FIRST`，封裝型用 `S_REG_FIRST_ENCAP`），之後每拍都是「本拍低位 + 上拍高位」往前補齊（`S_REG_STEADY`），封包結束時可能少一拍（`S_REG_LAST` / `S_REG_EMPTY`）。被移除的內容存在 `r_removed_data` 輸出成 `o_removed_data`（例如取出的 VLAN TCI），未致能時清 0。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `REMOVE_OFFSET` | `16` |  |
| `REMOVE_WIDTH` | `32` |  |
| `REG` | `1` |  |
| `W_USER` | `4` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`rx_parser`](../rx_parser/README.md) | [`u_vlan_remove`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L751) | `AXI_DWIDTH = AXI_DWIDTH`、`W_USER = NUM_LS_INST+USER_WIDTH+3+72`、`REMOVE_OFFSET = 96`、`REMOVE_WIDTH = 32` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_axis_reg` | [`axis_reg`](axis_reg.md) | if（REG） | [L389](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L389-L392) |

<details><summary>連線明細</summary>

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

## 埠

<details><summary>17 個埠</summary>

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

## 被誰使用

- [`rx_parser`](../rx_parser/README.md)：`u_vlan_remove`
