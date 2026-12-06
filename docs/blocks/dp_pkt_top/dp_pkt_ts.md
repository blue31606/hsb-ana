# `dp_pkt_ts`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **`dp_pkt_ts`**（`u_dp_pkt_ts`）

## 功能綜觀

frame 開始時間戳的收集，位於 `dp_pkt_top` 內。各輸入的 SOF 到來時記下當時的 PTP 時間，依優先權逐一寫入時間戳 RAM；header FSM 以輸入編號讀出，放進 metadata 封包。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv)（203 行）。分類：資料路徑・緩衝。

## 方塊圖

[![dp_pkt_ts block view](dp_pkt_ts.svg)](dp_pkt_ts.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_fifo` | [`reg_fifo`](../lib/reg_fifo.md) | 暫存各輸入的 SOF 請求與當時的 PTP 時間。 |
| `u_priority_arb` | [`priority_arb`](../lib/priority_arb.md) | 多個輸入同時有 SOF 時，依編號優先順序逐一寫入 RAM。 |
| `u_dp_ram` | [`dp_ram`](../lib/dp_ram.md) | 時間戳 RAM：每個輸入一格，寫入 SOF 時的 PTP 時間 |
| 本層邏輯「本層邏輯」 | — | PTP 時間戳的收集與分配。 |

### `u_reg_fifo`（reg_fifo）

暫存各輸入的 SOF 請求與當時的 PTP 時間。

- 輸入來自：本模組的輸入埠（i_ptp、i_req）；本層邏輯「本層邏輯」（fifo_rd）
- 輸出送往：`u_dp_ram`（ptp）；本層邏輯「本層邏輯」（fifo_dval、fifo_empty）
- 參數：`DATA_WIDTH = W_FIFO`、`DEPTH = FIFO_DEPTH`
- 原始碼：[L50](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L50-L53)

### `u_priority_arb`（priority_arb）

多個輸入同時有 SOF 時，依編號優先順序逐一寫入 RAM。

- 輸入來自：本層邏輯「本層邏輯」（arb_req）
- 輸出送往：本層邏輯「本層邏輯」（gnt）
- 參數：`WIDTH = N_INPT`
- 原始碼：[L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L119-L121)

### `u_dp_ram`（dp_ram）

時間戳 RAM：每個輸入一格，寫入 SOF 時的 PTP 時間；header FSM 以 `i_ptp_sel` 讀出。

- 輸入來自：`u_reg_fifo`（ptp）；本模組的輸入埠（i_ptp_sel）；本層邏輯「本層邏輯」（lsb_rd 等 4 條）
- 輸出送往：本模組的輸出埠（o_ptp）
- 參數：`DATA_WIDTH = W_PTP`、`RAM_DEPTH = N_INPT*4`、`ADDR_WIDTH = W_INPT+2`、`RAM_TYPE = "SIMPLE"`、`MEM_STYLE = "BLOCK"`
- 原始碼：[L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L177-L183)

### 本層邏輯「本層邏輯」

PTP 時間戳的收集與分配。多個來源的時間戳先排進 `u_reg_fifo`；FIFO 不空時取出一筆，把它的請求位元（`req`）交給 `u_priority_arb`，依優先權逐一服務：每次授權（`gnt`）就把時間戳寫進 `u_dp_ram` 中該輸入的位置（`ram_wr_addr = gnt_idx`）並清掉該請求，全部服務完才彈出 FIFO。RAM 每個輸入有兩格（ping-pong）：`wr_ptr[j]` 每寫一次前進，讀取端（`i_ram_rd`、`i_ptp_sel` 指定輸入）用 `rd_ptr[j]` 前進，兩個指標的最低位（`lsb_wr` / `lsb_rd`）組成 RAM 位址，讓寫入與讀出可以交錯而不覆蓋。

- 輸入來自：`u_reg_fifo`（fifo_dval、fifo_empty）；`u_priority_arb`（gnt）；本模組的輸入埠（i_ram_rd）
- 輸出送往：`u_priority_arb`（arb_req）；`u_reg_fifo`（fifo_rd）；`u_dp_ram`（lsb_rd 等 4 條）
- 詳細說明：[本層邏輯](dp_pkt_ts-logic.md)

## 參考

<details markdown="1"><summary>參數（1）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_INPT` | `4` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt_top`](README.md) | [`u_dp_pkt_ts`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L208) | `N_INPT = N_INPT` |

</details>

<details markdown="1"><summary>連線明細（10）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_fifo` | `u_dp_ram` | ptp | `ptp` |
| `u_reg_fifo` | `本層邏輯` | fifo_dval、fifo_empty | `fifo_dval`、`fifo_empty` |
| `u_priority_arb` | `本層邏輯` | gnt | `gnt` |
| `其他（輸入）` | `u_reg_fifo` | i_ptp、i_req | `i_ptp`、`i_req` |
| `其他（輸入）` | `u_dp_ram` | i_ptp_sel | `i_ptp_sel` |
| `其他（輸入）` | `本層邏輯` | i_ram_rd | `i_ram_rd` |
| `u_dp_ram` | `其他（輸出）` | o_ptp | `o_ptp` |
| `本層邏輯` | `u_priority_arb` | arb_req | `arb_req` |
| `本層邏輯` | `u_reg_fifo` | fifo_rd | `fifo_rd` |
| `本層邏輯` | `u_dp_ram` | lsb_rd 等 4 條 | `lsb_rd`、`lsb_wr`、`ram_wr`、`ram_wr_addr` |

</details>

<details markdown="1"><summary>埠（7）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_req` | 輸入 | `[N_INPT-1:0]` |
| `i_ptp` | 輸入 | `[79:0]` |
| `i_ptp_sel` | 輸入 | `[W_INPT-1:0]` |
| `i_ram_rd` | 輸入 | 1 |
| `o_ptp` | 輸出 | `[79:0]` |

</details>

被誰使用：[`dp_pkt_top`](README.md)（`u_dp_pkt_ts`）
