# `apb_intc_top`

位置：[`HOLOLINK_top`](../README.md) › **`apb_intc_top`**（`u_apb_intc`）

## 功能綜觀

APB 互連，整個 IP 一份。把各 APB master（ECB、`sys_init`、`eeprom_info`、事件序列器）的存取依位址分層解碼到所有模組的暫存器：第一層分大區塊，第二層再分到各 host 埠、sensor RX / TX、周邊與 RoCE。另有逾時看門狗：slave 太久沒回應時回錯誤。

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
| 本層邏輯：本層邏輯 | — | 兩件事。 |

### `u_apb_switch` 等 12 個（apb_switch）

APB 位址解碼與多工：每個 switch 依位址把上游存取分到下游的一組 slave（第一層分大區塊，第二層再分到各 host 埠、sensor RX / TX、周邊、RoCE 等），並把被選中 slave 的回應送回；逾時時回應錯誤。

### `u_apb_ff_lvl2`（apb_ff）

第一層與第二層 switch 之間的 APB 暫存級，切斷長路徑的時序。

### 本層邏輯：本層邏輯

兩件事。(1) APB 逾時看門狗：`penable` 拉起後 `err_wd_cnt` 每拍加一，數到 256（`err_wd_cnt[8]`）時 `apb_timeout` 成立並停止計數；這個旗標送到每一個 `apb_switch`；逾時時 `apb_switch` 以錯誤結束該筆存取。請求結束後計數清零。(2) 外部 APB 埠的打包：把 `N_EXT_APB` 個外接從端的 `psel` 拉成輸出向量 `o_apb_psel`，並把外部送回的 `pready`、`prdata`、`pserr` 組回內部的 `apb_s2m_ext` 結構；沒有外接埠的設定下 `o_apb_psel` 固定為 0。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `N_SENSOR_TX`

`N_SENSOR_TX > 0` 時產生一個 `apb_switch`（1 master → `N_SENSOR_TX` slave）把 sensor TX 位址區分給各通道；`0` 時 `o_apb_m2s_sen_tx` 全部為 0。

| 條件 | 產生的子區塊 |
|---|---|
| `N_SENSOR_TX>0` | `u_apb_switch_sensor_tx_ch`（apb_switch）、`u_apb_switch_sensor_tx`（apb_switch） |

只改變本模組自己邏輯的條件：以上條件都不成立（`else`）。

設定值：

- `N_SENSOR_TX` 預設 `0`
- `HOLOLINK_top` 的 `u_apb_intc` 傳入 `NUM_SENSOR_TX`

### `N_EXT_APB`

`N_EXT_APB > 0` 時第一層 switch 的第 1～`N_EXT_APB` 個輸出接到頂層的使用者 APB 埠（`o_apb_psel[i]` 各自一條，其餘訊號取第 0 個），回應來自 `i_apb_pready / prdata / pserr`；`0` 時使用者 APB 輸出全部為 0。

只改變本模組自己邏輯的條件：`N_EXT_APB>0`、以上條件都不成立（`else`）。

設定值：

- `N_EXT_APB` 預設 `2`
- `HOLOLINK_top` 的 `u_apb_intc` 傳入 `NUM_REG_INST`

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_apb_intc`）
