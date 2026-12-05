# `dp_pkt_ts`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **`dp_pkt_ts`**（`u_dp_pkt_ts`）

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv)（203 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![dp_pkt_ts block view](dp_pkt_ts.svg)](dp_pkt_ts.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](dp_pkt_ts-logic.md) | PTP 時間戳的收集與分配。 |

## 運作

PTP 時間戳的收集與分配。多個來源的時間戳先排進 `u_reg_fifo`；FIFO 不空時取出一筆，把它的請求位元（`req`）交給 `u_priority_arb`，依優先權逐一服務：每次授權（`gnt`）就把時間戳寫進 `u_dp_ram` 中該輸入的位置（`ram_wr_addr = gnt_idx`）並清掉該請求，全部服務完才彈出 FIFO。RAM 每個輸入有兩格（ping-pong）：`wr_ptr[j]` 每寫一次前進，讀取端（`i_ram_rd`、`i_ptp_sel` 指定輸入）用 `rd_ptr[j]` 前進，兩個指標的最低位（`lsb_wr` / `lsb_rd`）組成 RAM 位址，讓寫入與讀出可以交錯而不覆蓋。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_INPT` | `4` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt_top`](README.md) | [`u_dp_pkt_ts`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L208) | `N_INPT = N_INPT` |

## 注意事項

### DP-10

**低**｜每 VP 4 筆的 SOF 時間戳環狀 RAM 用 2-bit 指標，沒有滿的檢查：第 5 個未讀的 SOF 覆寫最舊的一筆，該 frame 的 metadata 拿到 4 個 frame 之後的時間戳（之後的 frame 不受影響）。前端 `reg_fifo` 滿時不寫入，SOF 遺失

- 觸發條件：一個 VP 累積超過 4 個未送 metadata 的 frame
- 確認方法：R
- 建議修正：寫指標追上讀指標時設溢位旗標到狀態暫存器

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_reg_fifo` | [`reg_fifo`](../lib/reg_fifo.md) |  | [L50](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L50-L53) |
| `u_priority_arb` | [`priority_arb`](../lib/priority_arb.md) |  | [L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L119-L121) |
| `u_dp_ram` | [`dp_ram`](../lib/dp_ram.md) |  | [L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L177-L183) |

<details><summary>連線明細</summary>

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

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_req` | 輸入 | `[N_INPT-1:0]` |
| `i_ptp` | 輸入 | `[79:0]` |
| `i_ptp_sel` | 輸入 | `[W_INPT-1:0]` |
| `i_ram_rd` | 輸入 | 1 |
| `o_ptp` | 輸出 | `[79:0]` |

## 被誰使用

- [`dp_pkt_top`](README.md)：`u_dp_pkt_ts`
