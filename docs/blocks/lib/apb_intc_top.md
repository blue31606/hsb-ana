# `apb_intc_top`

位置：[`HOLOLINK_top`](../README.md) › **`apb_intc_top`**（`u_apb_intc`）

原始碼：[`fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv)（487 行）。分類：控制・暫存器（APB）。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![apb_intc_top block view](apb_intc_top.svg)](apb_intc_top.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](apb_intc_top-logic.md) | 兩件事。 |

## 運作

兩件事。(1) APB 逾時看門狗：`penable` 拉起後 `err_wd_cnt` 每拍加一，數到 256（`err_wd_cnt[8]`）時 `apb_timeout` 成立並停止計數；這個旗標送到每一個 `apb_switch`；逾時時 `apb_switch` 以錯誤結束該筆存取。請求結束後計數清零。(2) 外部 APB 埠的打包：把 `N_EXT_APB` 個外接從端的 `psel` 拉成輸出向量 `o_apb_psel`，並把外部送回的 `pready`、`prdata`、`pserr` 組回內部的 `apb_s2m_ext` 結構；沒有外接埠的設定下 `o_apb_psel` 固定為 0。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_EXT_APB` | `2` |  |
| `N_PER` | `2` |  |
| `N_MPORT` | `4` |  |
| `N_SENSOR_RX` | `2` |  |
| `N_SENSOR_RX_MOD` | `1` |  |
| `N_SENSOR_TX` | `0` |  |
| `N_SENSOR_TX_MOD` | `1` |  |
| `N_HOST` | `2` |  |
| `N_HOST_MOD` | `4` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_apb_intc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L629) | `N_EXT_APB = NUM_REG_INST`、`N_SENSOR_RX = NUM_SENSOR_RX`、`N_SENSOR_RX_MOD = num_sen_rx_mod`、`N_SENSOR_TX = NUM_SENSOR_TX`、`N_SENSOR_TX_MOD = num_sen_tx_mod`、`N_HOST = `HOST_IF_INST`、`N_HOST_MOD = num_host_mod`、`N_PER = 3`、`N_MPORT = 4` |

## Instance

APB 由 `u_apb_switch_int` 接到 5 個 instance（不畫）：`APB（埠）`、`u_apb_switch_peri`、`u_apb_switch_roce`、`u_apb_switch_sensor_txrx`、`u_apb_switch_host_ch`。

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_apb_switch` | [`apb_switch`](apb_switch.md) |  | [L114](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L114-L120) |
| `u_apb_ff_lvl2` | [`apb_ff`](apb_ff.md) |  | [L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L150) |
| `u_apb_switch_int` | [`apb_switch`](apb_switch.md) |  | [L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L159-L164) |
| `u_apb_switch_peri` | [`apb_switch`](apb_switch.md) |  | [L183](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L183-L188) |
| `u_apb_switch_roce` | [`apb_switch`](apb_switch.md) |  | [L224](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L224-L229) |
| `u_apb_switch_glb` | [`apb_switch`](apb_switch.md) |  | [L252](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L252-L257) |
| `u_apb_switch_sensor_txrx` | [`apb_switch`](apb_switch.md) |  | [L280](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L280-L285) |
| `u_apb_switch_sensor_rx_ch` | [`apb_switch`](apb_switch.md) |  | [L305](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L305-L310) |
| `u_apb_switch_sensor_rx` | [`apb_switch`](apb_switch.md) | for（k<N_SENSOR_RX） | [L328](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L328-L333) |
| `u_apb_switch_sensor_tx_ch` | [`apb_switch`](apb_switch.md) | if（N_SENSOR_TX>0） | [L351](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L351-L356) |
| `u_apb_switch_sensor_tx` | [`apb_switch`](apb_switch.md) | if（N_SENSOR_TX>0）；for（m<N_SENSOR_TX） | [L368](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L368-L373) |
| `u_apb_switch_host_ch` | [`apb_switch`](apb_switch.md) |  | [L402](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L402-L407) |
| `u_apb_switch_host` | [`apb_switch`](apb_switch.md) | for（m<N_HOST） | [L429](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L429-L434) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `APB（輸入）` | `u_apb_switch` | APB | `i_apb_m2s` |
| `其他（輸入）` | `本層邏輯` | i_apb_prdata 等 3 條 | `i_apb_prdata`、`i_apb_pready`、`i_apb_pserr` |
| `u_apb_switch_glb` | `APB（輸出）` | APB | `o_apb_m2s_dev` |
| `u_apb_switch_host` | `APB（輸出）` | APB | `o_apb_m2s_host` |
| `u_apb_switch_sensor_rx` | `APB（輸出）` | APB | `o_apb_m2s_sen_rx` |
| `u_apb_switch_sensor_tx` | `APB（輸出）` | APB | `o_apb_m2s_sen_tx` |
| `u_apb_switch` | `其他（輸出）` | APB | `o_apb_paddr`、`o_apb_penable`、`o_apb_pwdata`、`o_apb_pwrite` |
| `u_apb_switch` | `u_apb_ff_lvl2` | APB | `s_apb_m2s` |
| `u_apb_ff_lvl2` | `u_apb_switch_int` | APB | `s_apb_m2s_ff` |
| `u_apb_switch_host_ch` | `u_apb_switch_host` | APB | `s_apb_m2s_host_ch` |
| `u_apb_switch_peri` | `APB（輸出）` | APB | `o_apb_m2s_per` |
| `u_apb_switch_roce` | `APB（輸出）` | APB | `o_apb_m2s_ram` |
| `u_apb_switch_roce` | `u_apb_switch_glb` | APB | `s_apb_m2s_roce` |
| `u_apb_switch_sensor_rx_ch` | `u_apb_switch_sensor_rx` | APB | `s_apb_m2s_sen_rx_ch` |
| `u_apb_switch_sensor_tx_ch` | `u_apb_switch_sensor_tx` | APB | `s_apb_m2s_sen_tx_ch` |
| `u_apb_switch_sensor_txrx` | `u_apb_switch_sensor_rx_ch` | APB | `s_apb_m2s_sen_txrx` |
| `u_apb_switch_sensor_txrx` | `u_apb_switch_sensor_tx_ch` | APB | `s_apb_m2s_sen_txrx` |
| `本層邏輯` | `u_apb_switch` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_int` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_peri` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_roce` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_glb` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_sensor_txrx` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_sensor_rx_ch` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_sensor_rx` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_sensor_tx_ch` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_sensor_tx` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_host_ch` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `u_apb_switch_host` | apb_timeout | `apb_timeout` |
| `本層邏輯` | `其他（輸出）` | o_apb_psel | `o_apb_psel` |

</details>

## 埠

<details><summary>26 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_apb_s2m_dev` | 輸入 | `apb_s2m` |
| `o_apb_m2s_dev` | 輸出 | `apb_m2s` |
| `i_apb_s2m_sen_rx` | 輸入 | `apb_s2m` |
| `o_apb_m2s_sen_rx` | 輸出 | `apb_m2s` |
| `i_apb_s2m_sen_tx` | 輸入 | `apb_s2m` |
| `o_apb_m2s_sen_tx` | 輸出 | `apb_m2s` |
| `i_apb_s2m_host` | 輸入 | `apb_s2m` |
| `o_apb_m2s_host` | 輸出 | `apb_m2s` |
| `i_apb_s2m_ram` | 輸入 | `apb_s2m` |
| `o_apb_m2s_ram` | 輸出 | `apb_m2s` |
| `i_apb_s2m_per` | 輸入 | `apb_s2m` |
| `o_apb_m2s_per` | 輸出 | `apb_m2s` |
| `o_apb_psel` | 輸出 | `[N_MIN_EXT_APB-1:0]` |
| `o_apb_penable` | 輸出 | 1 |
| `o_apb_paddr` | 輸出 | `[31:0]` |
| `o_apb_pwdata` | 輸出 | `[31:0]` |
| `o_apb_pwrite` | 輸出 | 1 |
| `i_apb_pready` | 輸入 | `[N_MIN_EXT_APB-1:0]` |
| `i_apb_prdata` | 輸入 | `[31:0]` |
| `i_apb_pserr` | 輸入 | `[N_MIN_EXT_APB-1:0]` |
| `i_apb_s2m_bridge` | 輸入 | `apb_s2m` |
| `o_apb_m2s_bridge` | 輸出 | `apb_m2s` |

</details>

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_apb_intc`
