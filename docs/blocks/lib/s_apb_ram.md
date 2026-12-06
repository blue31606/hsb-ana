# `s_apb_ram`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](../dp_pkt_top/README.md) › **`s_apb_ram`**（`u_config_ram`）

## 功能綜觀

APB 可讀寫的 RAM，同時給使用端讀寫（config RAM、QP RAM 等）。APB 端的讀寫請求同步到使用端時脈執行，完成後同步回 APB 時脈產生 `pready`。

原始碼：[`fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv)（185 行）。分類：控制・暫存器（APB）。

## 方塊圖

[![s_apb_ram block view](s_apb_ram.svg)](s_apb_ram.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_wr_en_sync` | [`data_sync`](data_sync.md) | 把 APB 時脈的寫入致能同步到使用端時脈。 |
| `u_rd_en_sync` | [`data_sync`](data_sync.md) | 把 APB 時脈的讀取致能同步到使用端時脈。 |
| `u_rdy_sync` | [`data_sync`](data_sync.md) | 把使用端完成的訊號同步回 APB 時脈，產生 `pready`。 |
| 本層邏輯「本層邏輯」 | — | APB 可存取的 RAM，同時給使用端讀寫。 |

### `u_wr_en_sync`（data_sync）

把 APB 時脈的寫入致能同步到使用端時脈。

- 輸入來自：本層邏輯「本層邏輯」（reg_wren）
- 輸出送往：本模組的輸出埠（o_rd_data_valid）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`
- 原始碼：[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L108-L112)

### `u_rd_en_sync`（data_sync）

把 APB 時脈的讀取致能同步到使用端時脈。

- 輸入來自：本層邏輯「本層邏輯」（reg_rden）
- 輸出送往：本模組的輸出埠（o_rd_data_valid）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`
- 原始碼：[L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L119-L123)

### `u_rdy_sync`（data_sync）

把使用端完成的訊號同步回 APB 時脈，產生 `pready`。

- 輸入來自：本層邏輯「本層邏輯」（reg_rdy_prev）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 3`
- 原始碼：[L141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L141-L145)

### 本層邏輯「本層邏輯」

APB 可存取的 RAM，同時給使用端讀寫。APB 端（`i_aclk`）把 `psel & penable` 轉成一拍的 `reg_wren` / `reg_rden`，並鎖存位址與寫入值；這兩個脈衝經 `u_wr_en_sync` / `u_rd_en_sync` 同步到使用端時脈（`i_pclk`）。使用端時脈下 RAM 只有一個埠，所以 APB 存取優先：同步後的 APB 讀寫那一拍，RAM 位址、資料、致能都改用 APB 的值；這時 `o_rd_data_valid` 為 0，使用端的讀取被擋下，之後再用 `addr_prev` 重讀一次。APB 讀值暫存在 `reg_rdata_q`，經 `u_rdy_sync` 回到 APB 時脈當 `pready`；位址超過 `R_CTRL` 時讀值是 `0xBADADD12`。

- 輸入來自：本模組的輸入埠（i_addr 等 4 條）
- 輸出送往：本模組的輸出埠（o_rd_data）；`u_rd_en_sync`（reg_rden）；`u_rdy_sync`（reg_rdy_prev）；`u_wr_en_sync`（reg_wren）
- 詳細說明：[本層邏輯](s_apb_ram-logic.md)

## 運作細節

### `s_apb_ram`

[s_apb_ram.sv#L16–L184](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv#L16-L184)：APB 端與模組端共用一個**單埠** block RAM，RAM 本身在模組時脈域。用在 `dp_pkt` 設定 RAM（512 word）、事件序列 RAM（1024 word）與 RoCE QP RAM。

| 步驟 | 時脈域 | 行為 |
|---|---|---|
| 1 | APB | `penable` 時鎖住位址與資料，產生 `reg_wren` / `reg_rden`（電位，直到 `pready`） |
| 2 | 模組 | `data_sync` 後得到 `reg_wren_sync` / `reg_rden_sync`，**APB 優先佔用 RAM 埠**：位址、資料、寫入致能都切到 APB 的值 |
| 3 | 模組 | 下一拍設 `reg_rdy_prev`，鎖住讀回資料（超出範圍時為 `0xBADADD12`） |
| 4 | APB | `reg_rdy_prev` 同步回來後回 `pready` |

模組端的影響：

- APB 存取期間與之後一拍，`o_rd_data_valid = 0`，模組讀到的資料無效。`dp_pkt_top` 的 `fsm_cnt` 只在 `cfg_ram_rd_valid` 時前進，所以會等待而不會讀錯。
- 模組寫入（`i_wr_en`）在這段期間被忽略。`dp_pkt_top` 的 PSN 回寫在 `fsm_cnt == 15` 期間持續拉高 `wr_en`，而 `fsm_cnt` 這時也停住，所以 APB 結束後仍會寫入；若 host 剛好同時寫同一個 PSN word，最後的值是模組寫的那一個。

## 參考

<details markdown="1"><summary>參數（3）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `R_CTRL` | `512` |  |
| `R_TOTL` | `512` |  |
| `R_WIDTH` | `32` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md) | [`u_config_ram`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L79) | `R_CTRL = 1024`、`R_WIDTH = 32`、`R_TOTL = 2**12` |
| [`dp_pkt_top`](../dp_pkt_top/README.md) | [`u_config_ram`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L253) | `R_CTRL = 512`、`R_WIDTH = 32`、`R_TOTL = 2**ADDR_SW_ROCE` |
| [`roce_ack`](../rx_parser/roce_ack.md) | [`u_host_qp_ram`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L553) | `R_CTRL = 2`、`R_WIDTH = 32`、`R_TOTL = 2*4` |

</details>

<details markdown="1"><summary>連線明細（7）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | i_addr 等 4 條 | `i_addr`、`i_rd_en`、`i_wr_data`、`i_wr_en` |
| `u_rd_en_sync` | `其他（輸出）` | o_rd_data_valid | `o_rd_data_valid` |
| `u_wr_en_sync` | `其他（輸出）` | o_rd_data_valid | `o_rd_data_valid` |
| `本層邏輯` | `其他（輸出）` | o_rd_data | `o_rd_data` |
| `本層邏輯` | `u_rd_en_sync` | reg_rden | `reg_rden` |
| `本層邏輯` | `u_rdy_sync` | reg_rdy_prev | `reg_rdy_prev` |
| `本層邏輯` | `u_wr_en_sync` | reg_wren | `reg_wren` |

</details>

<details markdown="1"><summary>埠（12）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_addr` | 輸入 | `[W_COFST-1:0]` |
| `o_rd_data` | 輸出 | `[R_WIDTH-1:0]` |
| `o_rd_data_valid` | 輸出 | 1 |
| `i_wr_data` | 輸入 | `[R_WIDTH-1:0]` |
| `i_wr_en` | 輸入 | 1 |
| `i_rd_en` | 輸入 | 1 |

</details>

被誰使用：[`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)（`u_config_ram`）；[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_config_ram`）；[`roce_ack`](../rx_parser/roce_ack.md)（`u_host_qp_ram`）
