### `s_apb_reg`

每個模組的暫存器區塊（`W_OFST = 8`，0x100 byte）：

| 範圍 | 內容 |
|---|---|
| 0x00 – 0x7C | `N_CTRL` 個 RW 暫存器（`R_CTRL = 32`） |
| 0x80 – 0xFC | `N_STAT` 個 RO 暫存器 |
| 其他 | 讀回 `0xBADADD12`，`pserr = 1` |

時序：APB setup 那拍記下位址與資料，下一拍寫入並回 `pready`，所以每次存取 2 個 APB 時脈（加上匯流排各級延遲）。

跨時脈（[L156–L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L156-L218)）：

| 模式 | 控制暫存器（APB → 模組） | 狀態暫存器（模組 → APB） |
|---|---|---|
| `SAME_CLK` | 直接連線 | 直接連線 |
| `SYNC_CLK` | 一級暫存 | 一級暫存 |
| 預設 | 每個暫存器一個 `reg_cdc`，寫入時觸發 | 每個暫存器一個 `reg_cdc`，持續重新取樣 |

因為每個暫存器各自跨時脈，同一模組的多個控制暫存器在模組端**不保證同時更新**。需要原子性的地方，RTL 另外用「寫入觸發」的方式處理（例如 `tx_stream_buffer` 的 `prog_thresh_ena` 上升緣、`packetizer` 的 RAM 寫入）。
