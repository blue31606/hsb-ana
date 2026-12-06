# `apb_switch`

位置：[`HOLOLINK_top`](../README.md) › [`apb_intc_top`](apb_intc_top.md) › **`apb_switch`**（`u_apb_switch`）

## 功能綜觀

APB 位址解碼與多工：多個 master 時先以 `rrarb` 選出一個，再依位址選出一個 slave，把請求送過去、把該 slave 的回應送回；逾時時回應錯誤與固定值。

原始碼：[`fpga/nv_hsb_ip/lib_apb/apb_switch.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv)（227 行）。分類：控制・暫存器（APB）。

## 方塊圖

[![apb_switch block view](apb_switch.svg)](apb_switch.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `rrarb_inst` | [`rrarb`](rrarb.md) | 多個 APB master 同時存取時，輪流選出一個 master（`apb_midx`）。 |
| 本層邏輯「本層邏輯」 | — | APB 一對多（以及可選的多對一）交換。 |

### `rrarb_inst`（rrarb）

多個 APB master 同時存取時，輪流選出一個 master（`apb_midx`）。

- 輸入來自：本層邏輯「本層邏輯」（IDLE 等 3 條）
- 輸出送往：本層邏輯「本層邏輯」（apb_midx、apb_midx_grant_onehot）
- 參數：`WIDTH = N_MPORT`、`STICKY_EN = 0`
- 所在區塊：else
- 原始碼：[L92](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L92-L95)

### 本層邏輯「本層邏輯」

APB 一對多（以及可選的多對一）交換。目標從端由位址高位決定：`apb_sidx = paddr[W_OFSET+W_SW-1:W_OFSET]`，超出 `N_SPORT` 時不選任何從端；送給從端的 `paddr` 只保留低 `W_OFSET` 位。有多個主端時由 `rrarb_inst` 輪流授權（`apb_midx`），單主端時固定為 0。暫存版本的狀態機：IDLE 看到授權的 `psel` 就鎖存位址與資料並選中從端 → REQUESTED 拉 `penable` 等 `pready`（或逾時 / 主端放棄）→ 清掉輸出 → DELAY 等 10 拍再回 IDLE（讓同一主端有時間排下一筆，維持仲裁）。回應方向把選中從端的 `pready` / `prdata` / `pserr` 送回；`i_apb_timeout` 時強制回 `pready`、`pserr` 與讀值 `0xBADADD12`。

- 輸入來自：`rrarb_inst`（apb_midx、apb_midx_grant_onehot）；埠 `APB`（APB）；本模組的輸入埠（i_apb_timeout）
- 輸出送往：`rrarb_inst`（IDLE 等 3 條）；埠 `APB`（APB）
- 詳細說明：[本層邏輯](apb_switch-logic.md)

## 運作細節

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`apb_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_pkg.sv) | 42 | `apb_m2s` / `apb_s2m` struct |
| [`apb_intc_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv) | 486 | 解碼樹、watchdog |
| [`apb_switch.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv) | 226 | 多 master 仲裁 + 位址分派 |
| [`s_apb_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv) | 219 | 暫存器區塊 + CDC |
| [`s_apb_ram.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv) | 184 | APB 可讀寫、模組也可讀寫的 RAM |
| [`m_apb_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv) | 169 | APB master：依序寫一串 `{addr, data}` |
| [`apb_ff.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv) | 54 | APB 暫存級（時序） |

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

### `apb_switch`

| 行為 | 說明 |
|---|---|
| 位址分派 | `addr[W_OFSET+W_SW-1 : W_OFSET]` 選 slave；**往下傳的位址只保留 `addr[W_OFSET-1:0]`**，所以每個模組看到的都是自己的區域位址 |
| 超出範圍 | index ≥ `N_SPORT` 時不選任何 slave，靠 watchdog 逾時結束 |
| 多 master | `rrarb` round-robin；一次 transaction 結束後進 `DELAY` 10 拍才回 `IDLE` |
| 回應合併 | `MERGE_COMPLETER_SIG = 1` 時把所有 slave 的 `pready` / `prdata` / `pserr` OR 起來（未選中的 slave 輸出 0） |

### Watchdog

[`apb_intc_top.sv#L77–L102`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L77-L102)：任何 transaction 的 `penable` 持續 256 個 APB 時脈沒有完成，`apb_timeout` 拉高；各級 `apb_switch` 收到後回 `pready = 1`、`pserr = 1`、`prdata = 0xBADADD12`。ECB 因此回 `INVALID_ADDR`。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `N_MPORT`

`N_MPORT == 1` 時 master 索引固定為 0，直接把該 master 的請求依位址轉給對應 slave；多個 master 時需經仲裁選出 `apb_midx`。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 以上條件都不成立（`else`） | `rrarb_inst`（rrarb） | [L75–L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L75-L173) |

只有宣告、assign 或 always 的分支：

- `N_MPORT == 1`：[L57–L74](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L57-L74)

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

只有宣告、assign 或 always 的分支：

- `MERGE_COMPLETER_SIG`：[L187–L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L187-L202)
- `N_MPORT != 1`：[L203–L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L203-L210)
- 以上條件都不成立（`else`）：[L211–L217](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_switch.sv#L211-L217)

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

## 參考

<details markdown="1"><summary>參數（5）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_MPORT` | `1` |  |
| `N_SPORT` | `2` |  |
| `W_OFSET` | `8` | offset address width |
| `W_SW` | `4` |  |
| `MERGE_COMPLETER_SIG` | `1` | Merge Completer (pserr, prdata, pready) signals to reduce LUT |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L120) | `N_MPORT = N_MPORT`、`N_SPORT = N_EXT_APB+1`、`W_OFSET = ADDR_SW_USER`、`W_SW = W_ADDR-ADDR_SW_USER`、`MERGE_COMPLETER_SIG = 0` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_int`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L164) | `N_MPORT = 1`、`N_SPORT = 7`、`W_OFSET = ADDR_SW_HOLOLINK`、`W_SW = ADDR_SW_USER-ADDR_SW_HOLOLINK` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_peri`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L188) | `N_MPORT = 1`、`N_SPORT = 3`、`W_OFSET = ADDR_SW_PERI`、`W_SW = ADDR_SW_HOLOLINK-ADDR_SW_PERI` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_roce`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L229) | `N_MPORT = 1`、`N_SPORT = 4`、`W_OFSET = ADDR_SW_ROCE`、`W_SW = ADDR_SW_HOLOLINK-ADDR_SW_ROCE` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_glb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L257) | `N_MPORT = 1`、`N_SPORT = 4`、`W_OFSET = w_ofst`、`W_SW = ADDR_SW_ROCE-w_ofst` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_sensor_txrx`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L285) | `N_MPORT = 1`、`N_SPORT = SENSOR_TXRX`、`W_OFSET = ADDR_SW_IF`、`W_SW = ADDR_SW_HOLOLINK-ADDR_SW_IF` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_sensor_rx_ch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L310) | `N_MPORT = 1`、`N_SPORT = N_SENSOR_RX`、`W_OFSET = ADDR_SW_CH`、`W_SW = ADDR_SW_IF-ADDR_SW_CH` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_sensor_rx`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L333) | `N_MPORT = 1`、`N_SPORT = N_SENSOR_RX_MOD`、`W_OFSET = w_ofst`、`W_SW = ADDR_SW_CH-w_ofst` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_sensor_tx_ch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L356) | `N_MPORT = 1`、`N_SPORT = N_SENSOR_TX`、`W_OFSET = ADDR_SW_CH`、`W_SW = ADDR_SW_IF-ADDR_SW_CH` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_sensor_tx`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L373) | `N_MPORT = 1`、`N_SPORT = N_SENSOR_TX_MOD`、`W_OFSET = w_ofst`、`W_SW = ADDR_SW_CH-w_ofst` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_host_ch`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L407) | `N_MPORT = 1`、`N_SPORT = N_HOST`、`W_OFSET = ADDR_SW_CH`、`W_SW = ADDR_SW_HOLOLINK-ADDR_SW_CH` |
| [`apb_intc_top`](apb_intc_top.md) | [`u_apb_switch_host`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L434) | `N_MPORT = 1`、`N_SPORT = N_HOST_MOD`、`W_OFSET = w_ofst`、`W_SW = ADDR_SW_CH-w_ofst` |

</details>

<details markdown="1"><summary>連線明細（5）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `rrarb_inst` | `本層邏輯` | apb_midx、apb_midx_grant_onehot | `apb_midx`、`apb_midx_grant_onehot` |
| `APB（輸入）` | `本層邏輯` | APB | `i_apb_m2s` |
| `其他（輸入）` | `本層邏輯` | i_apb_timeout | `i_apb_timeout` |
| `本層邏輯` | `rrarb_inst` | IDLE 等 3 條 | `IDLE`、`apb_midx_req_onehot`、`state` |
| `本層邏輯` | `APB（輸出）` | APB | `o_apb_m2s` |

</details>

<details markdown="1"><summary>埠（7）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_apb_clk` | 輸入 | 1 |
| `i_apb_reset` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_apb_s2m` | 輸入 | `apb_s2m` |
| `o_apb_m2s` | 輸出 | `apb_m2s` |
| `i_apb_timeout` | 輸入 | 1 |

</details>

被誰使用：[`apb_intc_top`](apb_intc_top.md)（`u_apb_switch`、`u_apb_switch_int`、`u_apb_switch_peri`、`u_apb_switch_roce`、`u_apb_switch_glb`、`u_apb_switch_sensor_txrx`、`u_apb_switch_sensor_rx_ch`、`u_apb_switch_sensor_rx`、`u_apb_switch_sensor_tx_ch`、`u_apb_switch_sensor_tx`、`u_apb_switch_host_ch`、`u_apb_switch_host`）
