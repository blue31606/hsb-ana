# `apb_switch`

位置：[`HOLOLINK_top`](../README.md) › [`apb_intc_top`](apb_intc_top.md) › **`apb_switch`**（`u_apb_switch`）

## 功能綜觀

APB 位址解碼與多工：多個 master 時先以 `rrarb` 選出一個，再依位址選出一個 slave，把請求送過去、把該 slave 的回應送回；逾時時回應錯誤與固定值。

## 方塊圖

[![apb_switch block view](apb_switch.svg)](apb_switch.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `rrarb_inst` | [`rrarb`](rrarb.md) | 多個 APB master 同時存取時，輪流選出一個 master（`apb_midx`）。 |
| 本層邏輯：本層邏輯 | — | APB 一對多（以及可選的多對一）交換。 |

### `rrarb_inst`（rrarb）

多個 APB master 同時存取時，輪流選出一個 master（`apb_midx`）。

### 本層邏輯：本層邏輯

APB 一對多（以及可選的多對一）交換。目標從端由位址高位決定：`apb_sidx = paddr[W_OFSET+W_SW-1:W_OFSET]`，超出 `N_SPORT` 時不選任何從端；送給從端的 `paddr` 只保留低 `W_OFSET` 位。有多個主端時由 `rrarb_inst` 輪流授權（`apb_midx`），單主端時固定為 0。暫存版本的狀態機：IDLE 看到授權的 `psel` 就鎖存位址與資料並選中從端 → REQUESTED 拉 `penable` 等 `pready`（或逾時 / 主端放棄）→ 清掉輸出 → DELAY 等 10 拍再回 IDLE（讓同一主端有時間排下一筆，維持仲裁）。回應方向把選中從端的 `pready` / `prdata` / `pserr` 送回；`i_apb_timeout` 時強制回 `pready`、`pserr` 與讀值 `0xBADADD12`。

## 運作機制

| 行為 | 說明 |
|---|---|
| 位址分派 | `addr[W_OFSET+W_SW-1 : W_OFSET]` 選 slave；**往下傳的位址只保留 `addr[W_OFSET-1:0]`**，所以每個模組看到的都是自己的區域位址 |
| 超出範圍 | index ≥ `N_SPORT` 時不選任何 slave，靠 watchdog 逾時結束 |
| 多 master | `rrarb` round-robin；一次 transaction 結束後進 `DELAY` 10 拍才回 `IDLE` |
| 回應合併 | `MERGE_COMPLETER_SIG = 1` 時把所有 slave 的 `pready` / `prdata` / `pserr` OR 起來（未選中的 slave 輸出 0） |

### 解碼樹

```mermaid
flowchart TB
  M0["m_apb[0] ECB"] & M1["m_apb[1] sys_init"] & M2["m_apb[2] eeprom_info"] & M3["m_apb[3] ctrl_bus_evt"] --> L1
  L1["apb_switch L1<br/>4 master round-robin<br/>addr[31:28]"]
  L1 -- "0" --> FF["apb_ff"] --> L2["apb_switch L2<br/>addr[27:24]"]
  L1 -- "1..REG_INST" --> USR["使用者 APB<br/>o_apb_*"]
  L2 -- "0" --> RO["apb_switch<br/>addr[23:12]"]
  L2 -- "1" --> SEN["Sensor RX / TX 樹<br/>addr[23:21] / [20:16] / [15:8]"]
  L2 -- "2" --> HOST["Host 樹<br/>addr[23:16] / [15:8]"]
  L2 -- "3" --> PER["apb_switch<br/>addr[23:9]：SPI / I2C / UART"]
  L2 -- "6" --> BR["Bridge"]
  RO -- "0" --> GLB["apb_switch addr[11:8]<br/>glb / ptp / evt / ecb"]
  RO -- "1..3" --> RAM["APB RAM 0..2"]
```

完整位址表見 [memory-map.md](../system/memory-map.md)。

### Watchdog

任何 transaction 的 `penable` 持續 256 個 APB 時脈沒有完成，`apb_timeout` 拉高；各級 `apb_switch` 收到後回 `pready = 1`、`pserr = 1`、`prdata = 0xBADADD12`。ECB 因此回 `INVALID_ADDR`。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `N_MPORT`

`N_MPORT == 1` 時 master 索引固定為 0，直接把該 master 的請求依位址轉給對應 slave；多個 master 時需經仲裁選出 `apb_midx`。

| 條件 | 產生的子區塊 |
|---|---|
| 以上條件都不成立（`else`） | `rrarb_inst`（rrarb） |

只改變本模組自己邏輯的條件：`N_MPORT == 1`。

設定值：

- `N_MPORT` 預設 `1`
- `apb_intc_top` 的 `u_apb_switch` 傳入 `N_MPORT`
- `apb_intc_top` 的 `u_apb_switch_int` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_peri` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_roce` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_glb` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_txrx` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_rx_ch` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_rx` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_tx_ch` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_tx` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_host_ch` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_host` 傳入 `1`

### `MERGE_COMPLETER_SIG` / `N_MPORT`

| 條件 | 回應訊號的產生方式 |
|---|---|
| `MERGE_COMPLETER_SIG` | 所有 slave 的 `pserr / pready / prdata` 以 OR 合併（未被選中的 slave 回應為 0）。 |
| `N_MPORT != 1`（且不合併） | 依目前 slave `apb_sidx` 與狀態機選擇回應；timeout 時 `pserr = 1`、`pready = 1`、`prdata = 32'hBADADD12`。 |

只改變本模組自己邏輯的條件：`MERGE_COMPLETER_SIG`、`N_MPORT != 1`、以上條件都不成立（`else`）。

設定值：

- `MERGE_COMPLETER_SIG` 預設 `1`
- `apb_intc_top` 的 `u_apb_switch` 傳入 `0`
- `N_MPORT` 預設 `1`
- `apb_intc_top` 的 `u_apb_switch` 傳入 `N_MPORT`
- `apb_intc_top` 的 `u_apb_switch_int` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_peri` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_roce` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_glb` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_txrx` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_rx_ch` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_rx` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_tx_ch` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_sensor_tx` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_host_ch` 傳入 `1`
- `apb_intc_top` 的 `u_apb_switch_host` 傳入 `1`

## 相關

被誰使用：[`apb_intc_top`](apb_intc_top.md)（`u_apb_switch`、`u_apb_switch_int`、`u_apb_switch_peri`、`u_apb_switch_roce`、`u_apb_switch_glb`、`u_apb_switch_sensor_txrx`、`u_apb_switch_sensor_rx_ch`、`u_apb_switch_sensor_rx`、`u_apb_switch_sensor_tx_ch`、`u_apb_switch_sensor_tx`、`u_apb_switch_host_ch`、`u_apb_switch_host`）
