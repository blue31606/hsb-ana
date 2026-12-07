# `s_apb_ram`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](../dp_pkt_top/README.md) › **`s_apb_ram`**（`u_config_ram`）

## 功能綜觀

APB 可讀寫的 RAM，同時給使用端讀寫（config RAM、QP RAM 等）。APB 端的讀寫請求同步到使用端時脈執行，完成後同步回 APB 時脈產生 `pready`。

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
| 本層邏輯：本層邏輯 | — | APB 可存取的 RAM，同時給使用端讀寫。 |

### `u_wr_en_sync`（data_sync）

把 APB 時脈的寫入致能同步到使用端時脈。

### `u_rd_en_sync`（data_sync）

把 APB 時脈的讀取致能同步到使用端時脈。

### `u_rdy_sync`（data_sync）

把使用端完成的訊號同步回 APB 時脈，產生 `pready`。

### 本層邏輯：本層邏輯

APB 可存取的 RAM，同時給使用端讀寫。APB 端（`i_aclk`）把 `psel & penable` 轉成一拍的 `reg_wren` / `reg_rden`，並鎖存位址與寫入值；這兩個脈衝經 `u_wr_en_sync` / `u_rd_en_sync` 同步到使用端時脈（`i_pclk`）。使用端時脈下 RAM 只有一個埠，所以 APB 存取優先：同步後的 APB 讀寫那一拍，RAM 位址、資料、致能都改用 APB 的值；這時 `o_rd_data_valid` 為 0，使用端的讀取被擋下，之後再用 `addr_prev` 重讀一次。APB 讀值暫存在 `reg_rdata_q`，經 `u_rdy_sync` 回到 APB 時脈當 `pready`；位址超過 `R_CTRL` 時讀值是 `0xBADADD12`。

## 運作機制

APB 端與模組端共用一個**單埠** block RAM，RAM 本身在模組時脈域。用在 `dp_pkt` 設定 RAM（512 word）、事件序列 RAM（1024 word）與 RoCE QP RAM。

| 步驟 | 時脈域 | 行為 |
|---|---|---|
| 1 | APB | `penable` 時鎖住位址與資料，產生 `reg_wren` / `reg_rden`（電位，直到 `pready`） |
| 2 | 模組 | `data_sync` 後得到 `reg_wren_sync` / `reg_rden_sync`，**APB 優先佔用 RAM 埠**：位址、資料、寫入致能都切到 APB 的值 |
| 3 | 模組 | 下一拍設 `reg_rdy_prev`，鎖住讀回資料（超出範圍時為 `0xBADADD12`） |
| 4 | APB | `reg_rdy_prev` 同步回來後回 `pready` |

模組端的影響：

- APB 存取期間與之後一拍，`o_rd_data_valid = 0`，模組讀到的資料無效。`dp_pkt_top` 的 `fsm_cnt` 只在 `cfg_ram_rd_valid` 時前進，所以會等待而不會讀錯。
- 模組寫入（`i_wr_en`）在這段期間被忽略。`dp_pkt_top` 的 PSN 回寫在 `fsm_cnt == 15` 期間持續拉高 `wr_en`，而 `fsm_cnt` 這時也停住，所以 APB 結束後仍會寫入；若 host 剛好同時寫同一個 PSN word，最後的值是模組寫的那一個。

## 相關

被誰使用：[`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)（`u_config_ram`）；[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_config_ram`）；[`roce_ack`](../rx_parser/roce_ack.md)（`u_host_qp_ram`）
