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
- 模組寫入（`i_wr_en`）在這段期間被忽略。`dp_pkt_top` 的 PSN 回寫在 `fsm_cnt == 15` 期間持續拉高 `wr_en`，而 `fsm_cnt` 這時也停住，所以 APB 結束後仍會寫入；若 host 剛好同時寫同一個 PSN word，最後的值是模組寫的那一個（R + I）。
