# `glb_ctrl_top`

位置：[`HOLOLINK_top`](../README.md) › **`glb_ctrl_top`**（`u_glb_ctrl`）

## 功能綜觀

全域控制與狀態暫存器，以及 GPIO，整個 IP 一份。控制字輸出全域控制（`hsb_ctrl`）與 GPIO 的輸出值、方向；狀態字提供版本、UUID 與 GPIO 輸入。

## 方塊圖

[![glb_ctrl_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | 全域控制的 APB 暫存器：控制字輸出為全域控制、GPIO 輸出值與方向 |

### `u_reg_map`（s_apb_reg）

全域控制的 APB 暫存器：控制字輸出為全域控制、GPIO 輸出值與方向；狀態字為版本、UUID 與 GPIO 輸入。

## 運作機制

`glb_ctrl_top` 支援 `UUID_VAL` 參數（非 0 時在狀態區多 4 個暫存器放 UUID），但 `HOLOLINK_top` 沒有傳這個參數，所以 UUID 只出現在 BOOTP 封包裡。

### GPIO

reset 時 `gpio_o` = `GPIO_RESET_VALUE`（`HOLOLINK_def.svh`），`gpio_t` = 0。GPIO 輸入沒有同步器，跨時脈處理由 `s_apb_reg` 的狀態暫存器路徑負責。

`glb_ctrl_top` 的其他暫存器見 [boot_and_reset.md](../glb_ctrl_top/README.md#glb_ctrl_top)。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `UUID_VAL`

`UUID_VAL != 0` 時，狀態暫存器 `uuid_0`～`uuid_3` 依序為 `UUID_VAL` 的 [31:0]、[63:32]、[95:64]、[127:96]；`UUID_VAL = 0` 時這四個暫存器不被指定（維持狀態暫存器的預設值）。

只改變本模組自己邏輯的條件：`UUID_VAL != '0`。

設定值：

- `UUID_VAL` 預設 `'0`

## 暫存器

[暫存器位址與欄位](glb_ctrl_top-regs.md)：`u_reg_map`，共 30 個暫存器。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_glb_ctrl`）
