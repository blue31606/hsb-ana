# `glb_ctrl_top`

位置：[`HOLOLINK_top`](../README.md) › **`glb_ctrl_top`**（`u_glb_ctrl`）

原始碼：[`fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv)（132 行）。分類：控制・暫存器（APB）。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![glb_ctrl_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [暫存器](glb_ctrl_top-regs.md) | `u_reg_map` 的位址與用途；總表 30 個暫存器 |

## 說明

### `glb_ctrl_top`

基底 `0x0000_0000`（[all-registers.md](../system/registers.md#區塊總覽)）。

| Offset | 名稱 | 說明 |
|---|---|---|
| 0x04 | `hsb_ctrl_0` | `[3]` 軟體系統 reset（`o_sw_sys_rst`） |
| 0x08 | `hsb_ctrl_1` | `o_sw_sen_rst[31:0] = ~hsb_ctrl_1`（給板級的感測器 reset；極性由板級決定） |
| 0x0C–0x48 | GPIO | 見 [peripherals.md](../glb_ctrl_top/README.md#gpioglb_ctrl_top) |
| 0x80 | `hsb_ver` | `{BUILD_REV[15:0], HOLOLINK_REV}` |
| 0x84 | `hsb_date` | `BUILD_REV[47:16]` |
| 0x88 | `hsb_stat` | `HOLOLINK_top` 接 0 |

`glb_ctrl_top` 支援 `UUID_VAL` 參數（非 0 時在狀態區多 4 個暫存器放 UUID），但 `HOLOLINK_top` 沒有傳這個參數，所以 UUID 只出現在 BOOTP 封包裡。

### GPIO（`glb_ctrl_top`）

| Offset | 名稱 | 說明 |
|---|---|---|
| 0x0C–0x28 | `gpio_o_0..7` | 輸出值（最多 256 個） |
| 0x2C–0x48 | `gpio_t_0..7` | 方向（`o_gpio_dir`，極性由板級決定） |
| 0x8C–0xA8 | `gpio_i_0..7` | 輸入值 |

reset 時 `gpio_o` = `GPIO_RESET_VALUE`（`HOLOLINK_def.svh`），`gpio_t` = 0。GPIO 輸入沒有同步器，跨時脈處理由 `s_apb_reg` 的狀態暫存器路徑負責。

`glb_ctrl_top` 的其他暫存器見 [boot_and_reset.md](../glb_ctrl_top/README.md#glb_ctrl_top)。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_GPIO` | `16` |  |
| `GPIO_RST_VAL` | `'0` |  |
| `SYNC_CLK` | `0` |  |
| `UUID_VAL` | `'0` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `UUID_VAL`

`UUID_VAL != 0` 時，狀態暫存器 `uuid_0`～`uuid_3` 依序為 `UUID_VAL` 的 [31:0]、[63:32]、[95:64]、[127:96]；`UUID_VAL = 0` 時這四個暫存器不被指定（維持狀態暫存器的預設值）。

只有宣告、assign 或 always 的分支：

- `UUID_VAL != '0`：[L115–L120](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L115-L120)

設定值：

- `UUID_VAL` 預設 `'0`

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_glb_ctrl`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L780) | `N_GPIO = `GPIO_INST`、`GPIO_RST_VAL = GPIO_RESET_VALUE`、`SYNC_CLK = SYNC_CLK_HIF_APB` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) |  | [L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L80-L86) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_map` | `其他（輸出）` | o_gpio 等 3 條 | `o_gpio`、`o_gpio_dir`、`o_hsb_ctrl` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `其他（輸入）` | `u_reg_map` | stat_reg | `stat_reg` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_hsb_ver` | 輸入 | `[31:0]` |
| `i_hsb_date` | 輸入 | `[31:0]` |
| `i_hsb_stat` | 輸入 | `[31:0]` |
| `o_hsb_ctrl` | 輸出 | `[63:0]` |
| `i_gpio` | 輸入 | `[N_GPIO-1:0]` |
| `o_gpio` | 輸出 | `[N_GPIO-1:0]` |
| `o_gpio_dir` | 輸出 | `[N_GPIO-1:0]` |

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_glb_ctrl`
