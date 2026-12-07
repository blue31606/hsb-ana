# `s_apb_reg`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`s_apb_reg`**（`u_reg_map`）

## 功能綜觀

APB slave 暫存器組：`N_CTRL` 個控制字（APB 可讀寫）與 `N_STAT` 個狀態字（唯讀），幾乎每個模組都用它當暫存器。依 APB 與使用端時脈的關係（同一時脈、同源、不同源）選擇直接連線、打一拍或 `reg_cdc` 跨時脈。

## 方塊圖

[![s_apb_reg block view](s_apb_reg.svg)](s_apb_reg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_ctrl_cdc` | [`reg_cdc`](reg_cdc.md) | 時脈不同源時（非 `SAME_CLK` 也非 `SYNC_CLK`）的跨時脈暫存器：控制字以 APB 寫入事件為更新點送到使用端時脈 |
| `u_ctrl_cdc` | [`reg_cdc`](reg_cdc.md) | 時脈不同源時（非 `SAME_CLK` 也非 `SYNC_CLK`）的跨時脈暫存器：控制字以 APB 寫入事件為更新點送到使用端時脈 |
| 本層邏輯：本層邏輯 | — | APB 控制暫存器本體：在 APB 時脈（`i_aclk`）下… |

### `u_ctrl_cdc`（reg_cdc）

時脈不同源時（非 `SAME_CLK` 也非 `SYNC_CLK`）的跨時脈暫存器：控制字以 APB 寫入事件為更新點送到使用端時脈；狀態字每拍從使用端時脈送回 APB 時脈。

### `u_ctrl_cdc`（reg_cdc）

時脈不同源時（非 `SAME_CLK` 也非 `SYNC_CLK`）的跨時脈暫存器：控制字以 APB 寫入事件為更新點送到使用端時脈；狀態字每拍從使用端時脈送回 APB 時脈。

### 本層邏輯：本層邏輯

APB 控制暫存器本體：在 APB 時脈（`i_aclk`）下，寫入且位址合法（`!reg_addrerr`）時把 `reg_wdata` 寫進 `reg_ctrl[reg_addr]`，同時 `reg_wdval` 拉一拍；reset 值來自參數 `RST_VAL` 的每 32 bit。`reg_ready` 在任何讀寫後一拍回應 APB。控制值再送到 `u_ctrl_cdc` 搬到使用端時脈（`i_pclk`）；同時脈設定下則直接用 `reg_ctrl_q` 打一拍輸出成 `o_ctrl`。

## 運作機制

每個模組的暫存器區塊（`W_OFST = 8`，0x100 byte）：

| 範圍 | 內容 |
|---|---|
| 0x00 – 0x7C | `N_CTRL` 個 RW 暫存器（`R_CTRL = 32`） |
| 0x80 – 0xFC | `N_STAT` 個 RO 暫存器 |
| 其他 | 讀回 `0xBADADD12`，`pserr = 1` |

時序：APB setup 那拍記下位址與資料，下一拍寫入並回 `pready`，所以每次存取 2 個 APB 時脈（加上匯流排各級延遲）。

跨時脈：

| 模式 | 控制暫存器（APB → 模組） | 狀態暫存器（模組 → APB） |
|---|---|---|
| `SAME_CLK` | 直接連線 | 直接連線 |
| `SYNC_CLK` | 一級暫存 | 一級暫存 |
| 預設 | 每個暫存器一個 `reg_cdc`，寫入時觸發 | 每個暫存器一個 `reg_cdc`，持續重新取樣 |

因為每個暫存器各自跨時脈，同一模組的多個控制暫存器在模組端不一定同時更新。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `SAME_CLK` / `SYNC_CLK`

每個 control / status 暫存器依時脈關係產生不同的跨域方式：

| 條件 | control（APB → `i_pclk`） | status（`i_pclk` → APB） |
|---|---|---|
| `SAME_CLK` | 直接連線 | 直接連線 |
| `SYNC_CLK`（非 `SAME_CLK`） | 在 `i_pclk` 打一拍（reset 值 `RST_VAL`） | 在 `i_aclk` 打一拍 |
| 其他 | `reg_cdc`，以 `reg_wdval` 為更新事件 | `reg_cdc`，每拍更新（`i_a_val = 1`） |

| 條件 | 產生的子區塊 |
|---|---|
| 以上條件都不成立（`else`） | `u_ctrl_cdc`（reg_cdc） |

只改變本模組自己邏輯的條件：`SAME_CLK`、`SYNC_CLK`。

設定值：

- `SAME_CLK` 預設 `0`
- `i2c_ctrl_fsm` 的 `u_reg_map` 傳入 `1`
- `spi_ctrl_fsm` 的 `u_reg_map` 傳入 `1`
- `uart_ctrl_fsm` 的 `u_reg_map` 傳入 `1`
- `SYNC_CLK` 預設 `0`
- `ctrl_bus_evt_int` 的 `u_reg_map` 傳入 `SYNC_CLK`
- `dp_pkt_top` 的 `u_reg_map` 傳入 `SYNC_CLK`
- `ecb_rdwr_ctrl` 的 `u_reg_map` 傳入 `SYNC_CLK`
- `eth_pkt` 的 `u_reg_map` 傳入 `SYNC_CLK`
- `glb_ctrl_top` 的 `u_reg_map` 傳入 `SYNC_CLK`
- `ptp_top` 的 `u_reg_map` 傳入 `SYNC_CLK`
- `bridge_pkt_proc` 的 `u_reg_map` 傳入 `SYNC_CLK`
- `rx_parser` 的 `u_reg_map` 傳入 `SYNC_CLK`

## 相關

被誰使用：[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`u_reg_map`）；[`data_gen`](../data_gen/README.md)（`u_s_data_gen_apb_reg`）；[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_reg_map`）；[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`u_reg_map`）；[`eth_pkt`](../eth_pkt/README.md)（`u_reg_map`）；[`glb_ctrl_top`](../glb_ctrl_top/README.md)（`u_reg_map`）；[`i2c_ctrl_fsm`](../i2c_ctrl_fsm/README.md)（`u_reg_map`）；[`packetizer_top`](../packetizer_top/README.md)（`u_reg_map`）；[`ptp_top`](../ptp_top/README.md)（`u_reg_map`）；[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_reg_map`）；[`rx_parser`](../rx_parser/README.md)（`u_reg_map`）；[`tx_stream_buffer`](../tx_stream_buffer/README.md)（`u_sensor_tx_data_regs`）；[`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md)（`u_reg_map`）；[`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)（`u_reg_map`）
