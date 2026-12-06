# `pause_gen`

位置：[`HOLOLINK_top`](../README.md) › **`pause_gen`**（`u_pause_gen`）

## 功能綜觀

每個 host 埠一份，在 `tx_stream_buffer` 要求時產生 Ethernet PAUSE 訊框（802.3x），送往 `eth_pkt`。請求持續時，每送出一次就倒數 quanta 對應的時間，數完再送下一次；請求解除（`i_start` 下降）時立即再送一次 PAUSE 以恢復傳輸。

原始碼：[`fpga/nv_hsb_ip/sensor_tx/pause_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv)（239 行）。分類：資料路徑・緩衝。

## 方塊圖

[![pause_gen block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `pause_to_axis` | [`vec_to_axis`](../lib/vec_to_axis.md) | 把 PAUSE 封包（目的 MAC `01-80-C2-00-00-01`、opcode、quanta 等）從向量轉成 AXIS 拍輸出。 |
| 本層邏輯「本層邏輯」 | — | 產生 Ethernet PAUSE 訊框的控制。 |

### `pause_to_axis`（vec_to_axis）

把 PAUSE 封包（目的 MAC `01-80-C2-00-00-01`、opcode、quanta 等）從向量轉成 AXIS 拍輸出。

- 輸入來自：本模組的輸入埠（pause_pkt_be）；本層邏輯「本層邏輯」（en_pause）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；本模組的輸出埠（o_busy）
- 參數：`DATA_WIDTH = PAUSE_WIDTH`、`PADDED_WIDTH = 60*8`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L174](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L174-L178)

### 本層邏輯「本層邏輯」

產生 Ethernet PAUSE 訊框的控制。`i_start` 上升時（且目前不忙）IDLE → LOAD → CNT_QUANTA：`en_pause` 拉起，由 `pause_to_axis` 送出 PAUSE 封包，並倒數 pause quanta，數完到 DONE。`i_start` 下降沿時進 RESUME_TRAFFIC：再送一次（quanta = 0 的）PAUSE 讓對方立即恢復傳送。另外統計每秒送了幾次 PAUSE：`heartbeat`（每秒一次的脈衝）經三級同步，上升沿時把 `pause_cnt` 存到 `pause_per_sec_cnt` 並歸零；每次離開 IDLE 就加一。

- 輸入來自：本模組的輸入埠（heartbeat）
- 輸出送往：`pause_to_axis`（en_pause）；埠 `o_axis_*`（o_axis_*）
- 詳細說明：[本層邏輯](pause_gen-logic.md)

## 參考

<details markdown="1"><summary>參數（2）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `AXI_UWIDTH` | `17` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_pause_gen`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1742) | `AXI_DWIDTH = `HOST_WIDTH` |

</details>

<details markdown="1"><summary>連線明細（6）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | heartbeat | `heartbeat` |
| `其他（輸入）` | `pause_to_axis` | pause_pkt_be | `pause_pkt_be` |
| `pause_to_axis` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `pause_to_axis` | `其他（輸出）` | o_busy | `o_busy` |
| `本層邏輯` | `pause_to_axis` | en_pause | `en_pause` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tuser` |

</details>

<details markdown="1"><summary>埠（13）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `pclk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `heartbeat` | 輸入 | 1 |
| `i_start` | 輸入 | 1 |
| `i_pause_time` | 輸入 | `[15:0]` |
| `i_dev_mac_addr` | 輸入 | `[47:0]` |
| `o_busy` | 輸出 | 1 |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | `[AXI_UWIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[AXI_KWIDTH-1:0]` |
| `i_axis_tready` | 輸入 | 1 |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`u_pause_gen`）
