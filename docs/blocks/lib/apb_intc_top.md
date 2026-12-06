# `apb_intc_top`

位置：[`HOLOLINK_top`](../README.md) › **`apb_intc_top`**（`u_apb_intc`）

## 功能綜觀

APB 互連，整個 IP 一份。把各 APB master（ECB、`sys_init`、`eeprom_info`、事件序列器）的存取依位址分層解碼到所有模組的暫存器：第一層分大區塊，第二層再分到各 host 埠、sensor RX / TX、周邊與 RoCE。另有逾時看門狗：slave 太久沒回應時回錯誤。

原始碼：[`fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv)（487 行）。分類：控制・暫存器（APB）。

## 方塊圖

[![apb_intc_top block view](apb_intc_top.svg)](apb_intc_top.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_apb_switch` 等 12 個 | [`apb_switch`](apb_switch.md) | APB 位址解碼與多工：每個 switch 依位址把上游存取分到下游的一組 slave（第一層分大區塊… |
| `u_apb_ff_lvl2` | [`apb_ff`](apb_ff.md) | 第一層與第二層 switch 之間的 APB 暫存級，切斷長路徑的時序。 |
| 本層邏輯「本層邏輯」 | — | 兩件事。 |

### `u_apb_switch` 等 12 個（apb_switch）

APB 位址解碼與多工：每個 switch 依位址把上游存取分到下游的一組 slave（第一層分大區塊，第二層再分到各 host 埠、sensor RX / TX、周邊、RoCE 等），並把被選中 slave 的回應送回；逾時時回應錯誤。

- 輸入來自：埠 `APB`（APB）；`u_apb_ff_lvl2`（APB）；`u_apb_switch_host_ch`（APB）；`u_apb_switch_roce`（APB）；`u_apb_switch_sensor_rx_ch`（APB）；`u_apb_switch_sensor_tx_ch`（APB）；`u_apb_switch_sensor_txrx`（APB）；`u_apb_switch_sensor_txrx`（APB）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）；本層邏輯「本層邏輯」（apb_timeout）
- 輸出送往：埠 `APB`（APB）；埠 `APB`（APB）；埠 `APB`（APB）；埠 `APB`（APB）；本模組的輸出埠（APB）；`u_apb_ff_lvl2`（APB）；`u_apb_switch_host`（APB）；埠 `APB`（APB）；埠 `APB`（APB）；`u_apb_switch_glb`（APB）；`u_apb_switch_sensor_rx`（APB）；`u_apb_switch_sensor_tx`（APB）；`u_apb_switch_sensor_rx_ch`（APB）；`u_apb_switch_sensor_tx_ch`（APB）
- 參數：`N_SPORT = N_EXT_APB+1`、`W_OFSET = ADDR_SW_USER`、`W_SW = W_ADDR-ADDR_SW_USER`、`MERGE_COMPLETER_SIG = 0`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L114](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L114-L120)

### `u_apb_ff_lvl2`（apb_ff）

第一層與第二層 switch 之間的 APB 暫存級，切斷長路徑的時序。

- 輸入來自：`u_apb_switch`（APB）
- 輸出送往：`u_apb_switch_int`（APB）
- 原始碼：[L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L150)

### 本層邏輯「本層邏輯」

兩件事。(1) APB 逾時看門狗：`penable` 拉起後 `err_wd_cnt` 每拍加一，數到 256（`err_wd_cnt[8]`）時 `apb_timeout` 成立並停止計數；這個旗標送到每一個 `apb_switch`；逾時時 `apb_switch` 以錯誤結束該筆存取。請求結束後計數清零。(2) 外部 APB 埠的打包：把 `N_EXT_APB` 個外接從端的 `psel` 拉成輸出向量 `o_apb_psel`，並把外部送回的 `pready`、`prdata`、`pserr` 組回內部的 `apb_s2m_ext` 結構；沒有外接埠的設定下 `o_apb_psel` 固定為 0。

- 輸入來自：本模組的輸入埠（i_apb_prdata 等 3 條）
- 輸出送往：`u_apb_switch`（apb_timeout）；`u_apb_switch_int`（apb_timeout）；`u_apb_switch_peri`（apb_timeout）；`u_apb_switch_roce`（apb_timeout）；`u_apb_switch_glb`（apb_timeout）；`u_apb_switch_sensor_txrx`（apb_timeout）；`u_apb_switch_sensor_rx_ch`（apb_timeout）；`u_apb_switch_sensor_rx`（apb_timeout）；`u_apb_switch_sensor_tx_ch`（apb_timeout）；`u_apb_switch_sensor_tx`（apb_timeout）；`u_apb_switch_host_ch`（apb_timeout）；`u_apb_switch_host`（apb_timeout）；本模組的輸出埠（o_apb_psel）
- 詳細說明：[本層邏輯](apb_intc_top-logic.md)

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `N_SENSOR_TX`

`N_SENSOR_TX > 0` 時產生一個 `apb_switch`（1 master → `N_SENSOR_TX` slave）把 sensor TX 位址區分給各通道；`0` 時 `o_apb_m2s_sen_tx` 全部為 0。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `N_SENSOR_TX>0` | `u_apb_switch_sensor_tx_ch`（apb_switch）、`u_apb_switch_sensor_tx`（apb_switch） | [L346–L383](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L346-L383) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L384–L386](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L384-L386)

設定值：

- `N_SENSOR_TX` 預設 `0`
- `HOLOLINK_top` 的 `u_apb_intc` 傳入 `NUM_SENSOR_TX`

### `N_EXT_APB`

`N_EXT_APB > 0` 時第一層 switch 的第 1～`N_EXT_APB` 個輸出接到頂層的使用者 APB 埠（`o_apb_psel[i]` 各自一條，其餘訊號取第 0 個），回應來自 `i_apb_pready / prdata / pserr`；`0` 時使用者 APB 輸出全部為 0。

只有宣告、assign 或 always 的分支：

- `N_EXT_APB>0`：[L446–L478](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L446-L478)
- 以上條件都不成立（`else`）：[L478–L484](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L478-L484)

設定值：

- `N_EXT_APB` 預設 `2`
- `HOLOLINK_top` 的 `u_apb_intc` 傳入 `NUM_REG_INST`

## 參考

<details markdown="1"><summary>參數（9）</summary>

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

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_apb_intc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L629) | `N_EXT_APB = NUM_REG_INST`、`N_SENSOR_RX = NUM_SENSOR_RX`、`N_SENSOR_RX_MOD = num_sen_rx_mod`、`N_SENSOR_TX = NUM_SENSOR_TX`、`N_SENSOR_TX_MOD = num_sen_tx_mod`、`N_HOST = `HOST_IF_INST`、`N_HOST_MOD = num_host_mod`、`N_PER = 3`、`N_MPORT = 4` |

</details>

<details markdown="1"><summary>連線明細（30）</summary>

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

<details markdown="1"><summary>埠（26）</summary>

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

被誰使用：[`HOLOLINK_top`](../README.md)（`u_apb_intc`）
