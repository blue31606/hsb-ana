# `reset_gen`

位置：[`HOLOLINK_top`](../README.md) › **`reset_gen`**（`u_rst_gen`）

## 功能綜觀

產生 IP 內各時脈域的 reset，整個 IP 一份。系統 reset 與軟體 reset 非同步進入，對 APB、HIF、PTP 與每個 sensor RX / TX 時脈各以一個 `reset_sync` 在該時脈下同步解除。

## 方塊圖

[![reset_gen block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_apb_rst` 等 5 個 | [`reset_sync`](../lib/reset_sync.md) | 每個時脈域一份的 reset 同步器（APB、HIF、PTP、sensor RX、sensor TX）… |

### `u_apb_rst` 等 5 個（reset_sync）

每個時脈域一份的 reset 同步器（APB、HIF、PTP、sensor RX、sensor TX）：reset 非同步進入，在該時脈下同步解除。

## 運作機制

```mermaid
flowchart LR
  SYS["i_sys_rst（板級，非同步）"] --> A & H & P & S
  CFG["hsb_ctrl[3]（軟體 reset，HIF 時脈）"] --> A
  A["reset_sync（APB）"] -- "o_apb_rst" --> H["reset_sync（HIF）"]
  A -- "o_apb_rst" --> P["reset_sync（PTP）"]
  A -- "o_apb_rst" --> S["reset_sync × N（各 SIF RX / TX）"]
```

- `reset_sync`：板級 reset（或 PLL 未鎖定）先經 `aasr_rst` → `aasr_rst_q` 兩級；第三級 `arst` 只給 `o_arst`。同步 reset `o_srst` 是 `aasr_rst_q` 再經 `srst[1:0]` 兩級，共 4 級。HSB 只用同步輸出。
- **串接**：只有 APB 的 `reset_sync` 直接看 `i_sys_rst | i_cfg_rst`，HIF、PTP、每個 SIF 的 reset 都以 `o_apb_rst` 作為同步 reset 來源，所以其他時脈域一定比 APB 晚釋放。
- 某個 SIF 時脈沒有在跑時，它的 `reset_sync` 不會釋放（暫存器初值為 1），相關的 FIFO 經 `cdc_reset_handshake` 保持停用。
- **軟體 reset 會自我清除**：`hsb_ctrl[3]`（`glb_ctrl_top` 的控制暫存器，經 `reg_cdc` 到 HIF 時脈）→ APB reset → HIF reset → HIF 端的暫存器副本被 reset 成 0 → `hsb_ctrl[3]` 回到 0 → reset 釋放。整個脈衝約 6–8 個 APB 時脈。這也是 host 寫入 `0x04 = 0x8` 後不等 ECB 回應的原因：回應路徑本身正在 reset。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `NUM_SENSOR_RX`

`> 0` 時為每個 sensor RX 時脈產生一個 `reset_sync`（以 `i_sys_rst` 非同步、`o_apb_rst` 同步），輸出 `o_sif_rx_rst[i]`；`0` 時 `o_sif_rx_rst = 0`。`HOLOLINK_top` 傳入 `SENSOR_RX_IF_INST`（未定義時 1）。

| 條件 | 產生的子區塊 |
|---|---|
| `NUM_SENSOR_RX > 0` | `u_sif_rx_rst`（reset_sync） |

只改變本模組自己邏輯的條件：以上條件都不成立（`else`）。

設定值：

- `NUM_SENSOR_RX` 預設 `2`
- `HOLOLINK_top` 的 `u_rst_gen` 傳入 `NUM_SENSOR_RX`

### `NUM_SENSOR_TX`

`> 0` 時為每個 sensor TX 時脈產生一個 `reset_sync`，輸出 `o_sif_tx_rst[i]`；`0` 時 `o_sif_tx_rst = 0`。`HOLOLINK_top` 傳入 `SENSOR_TX_IF_INST`（未定義時 0）。

| 條件 | 產生的子區塊 |
|---|---|
| `NUM_SENSOR_TX > 0` | `u_sif_tx_rst`（reset_sync） |

只改變本模組自己邏輯的條件：以上條件都不成立（`else`）。

設定值：

- `NUM_SENSOR_TX` 預設 `1`
- `HOLOLINK_top` 的 `u_rst_gen` 傳入 `NUM_SENSOR_TX`

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_rst_gen`）
