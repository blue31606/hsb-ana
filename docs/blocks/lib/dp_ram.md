# `dp_ram`

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md) › **`dp_ram`**（`data_buffer`）

## 功能綜觀

**雙埠 RAM 的行為模型：依 `MEM_STYLE` 選分散式或 block RAM，依 `RAM_TYPE` 選真雙埠（兩埠都可寫）或簡單雙埠（A 寫 B 讀）。**

## 方塊圖

[![dp_ram block view](dp_ram.svg)](dp_ram.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

**雙埠 RAM 的行為模型**，依參數選三種記憶體樣式（`lut_mem` 分散式、`blk_mem` block RAM、`mem` 一般）與兩種結構：TDP（真雙埠，A、B 各自時脈、各自可寫）或 SDP（簡單雙埠，A 寫、B 讀，同用 `clk_a`）。每個埠在 `en` 時讀出（read-first：同拍寫入時讀到舊值），寫入由 `we` 控制；讀出延遲一拍（`rd_data_*` 暫存）。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>2 組條件：MEM_STYLE、RAM_TYPE</summary>

### `MEM_STYLE`

`MEM_STYLE == "LUT"` 時 A、B 兩埠使用 `lut_mem`，`"BLOCK"` 時使用 `blk_mem`。

**只改變本模組自己邏輯的條件**：`MEM_STYLE == "LUT"`、`MEM_STYLE == "BLOCK"`、以上條件都不成立（`else`）。

設定值：

- `MEM_STYLE` 預設 `"AUTO"`
- `dp_pkt_ts` 的 `u_dp_ram` 傳入 `"BLOCK"`
- `i2c_ctrl_fsm` 的 `data_buffer` 傳入 `"BLOCK"`
- `spi_ctrl_fsm` 的 `data_buffer` 傳入 `"BLOCK"`

### `RAM_TYPE`

`RAM_TYPE == "TRUE"`（true dual-port）時 B 埠可讀可寫；其他值時 B 埠只讀（simple dual-port）。

**只改變本模組自己邏輯的條件**：`RAM_TYPE == "TRUE"`、以上條件都不成立（`else`）。

設定值：

- `RAM_TYPE` 預設 `"SIMPLE"`
- `dp_pkt_ts` 的 `u_dp_ram` 傳入 `"SIMPLE"`
- `i2c_ctrl_fsm` 的 `data_buffer` 傳入 `"SIMPLE"`
- `spi_ctrl_fsm` 的 `data_buffer` 傳入 `"SIMPLE"`

</details>

## 相關

被誰使用：[`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md)（`u_dp_ram`）；[`i2c_ctrl_fsm`](../i2c_ctrl_fsm/README.md)（`data_buffer`）；[`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md)（`data_buffer`）
