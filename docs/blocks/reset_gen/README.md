# `reset_gen`

位置：[`HOLOLINK_top`](../README.md) › **`reset_gen`**（`u_rst_gen`）

原始碼：[`fpga/nv_hsb_ip/reset_gen/reset_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv)（114 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![reset_gen block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 說明

### `reset_gen`

[reset_gen.sv#L16–L113](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L16-L113)、[reset_sync.sv#L16–L61](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reset_sync.sv#L16-L61)：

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

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `NUM_SENSOR_RX` | `2` |  |
| `NUM_SENSOR_TX` | `1` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `NUM_SENSOR_RX`

`> 0` 時為每個 sensor RX 時脈產生一個 `reset_sync`（以 `i_sys_rst` 非同步、`o_apb_rst` 同步），輸出 `o_sif_rx_rst[i]`；`0` 時 `o_sif_rx_rst = 0`。`HOLOLINK_top` 傳入 `SENSOR_RX_IF_INST`（未定義時 1）。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `NUM_SENSOR_RX > 0` | `u_sif_rx_rst`（reset_sync） | [L61–L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L61-L75) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L75–L77](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L75-L77)

設定值：

- `NUM_SENSOR_RX` 預設 `2`
- `HOLOLINK_top` 的 `u_rst_gen` 傳入 `NUM_SENSOR_RX`

### `NUM_SENSOR_TX`

`> 0` 時為每個 sensor TX 時脈產生一個 `reset_sync`，輸出 `o_sif_tx_rst[i]`；`0` 時 `o_sif_tx_rst = 0`。`HOLOLINK_top` 傳入 `SENSOR_TX_IF_INST`（未定義時 0）。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `NUM_SENSOR_TX > 0` | `u_sif_tx_rst`（reset_sync） | [L81–L95](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L81-L95) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L95–L97](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L95-L97)

設定值：

- `NUM_SENSOR_TX` 預設 `1`
- `HOLOLINK_top` 的 `u_rst_gen` 傳入 `NUM_SENSOR_TX`

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_rst_gen`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L234) | `NUM_SENSOR_RX = NUM_SENSOR_RX`、`NUM_SENSOR_TX = NUM_SENSOR_TX` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_apb_rst` | [`reset_sync`](../lib/reset_sync.md) |  | [L37](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L37) |
| `u_hif_rst` | [`reset_sync`](../lib/reset_sync.md) |  | [L49](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L49) |
| `u_sif_rx_rst` | [`reset_sync`](../lib/reset_sync.md) | if（NUM_SENSOR_RX > 0）；for `gen_sif_rx_rst`（i<NUM_SENSOR_RX） | [L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L64) |
| `u_sif_tx_rst` | [`reset_sync`](../lib/reset_sync.md) | if（NUM_SENSOR_TX > 0）；for `gen_sif_tx_rst`（i<NUM_SENSOR_TX） | [L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L84) |
| `u_ptp_rst` | [`reset_sync`](../lib/reset_sync.md) |  | [L101](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L101) |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_sys_rst` | 輸入 | 1 |
| `i_cfg_rst` | 輸入 | 1 |
| `i_sif_rx_clk` | 輸入 | `[(NUM_SENSOR_RX>0?NUM_SENSOR_RX:1)-1:0]` |
| `i_sif_tx_clk` | 輸入 | `[(NUM_SENSOR_TX>0?NUM_SENSOR_TX:1)-1:0]` |
| `i_hif_clk` | 輸入 | 1 |
| `i_apb_clk` | 輸入 | 1 |
| `i_ptp_clk` | 輸入 | 1 |
| `o_sif_rx_rst` | 輸出 | `[(NUM_SENSOR_RX>0?NUM_SENSOR_RX:1)-1:0]` |
| `o_sif_tx_rst` | 輸出 | `[(NUM_SENSOR_TX>0?NUM_SENSOR_TX:1)-1:0]` |
| `o_hif_rst` | 輸出 | 1 |
| `o_apb_rst` | 輸出 | 1 |
| `o_ptp_rst` | 輸出 | 1 |

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_rst_gen`
