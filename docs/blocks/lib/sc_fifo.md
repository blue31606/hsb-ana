# `sc_fifo`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`sc_fifo`**（`ipv4_buffer`）

## 功能綜觀

單時脈 FIFO：讀寫同一時脈，提供 full / empty、almost-full / almost-empty、筆數與溢位、欠位旗標；記憶體樣式依 `MEM_STYLE` 與深度選擇。

## 方塊圖

[![sc_fifo block view](sc_fifo.svg)](sc_fifo.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

單時脈 FIFO：`wr_en = wr & ~full` 時寫 `mem[wr_ptr]`、指標前進；`rd_en = rd & ~empty` 時讀出 `dout`，下一拍 `dval`。`count` 是目前筆數；`full` / `empty` / `afull` / `aempty` 都是暫存器輸出，由「下一拍的筆數」加上這拍是否還在讀寫算出，不會有組合路徑。依參數選擇記憶體樣式（LUT / block RAM / 一般）與同步或非同步 reset。`over` / `under` 標出滿時寫、空時讀的錯誤請求。

- 深度向上取 2 的冪次；`dout` 是暫存輸出（`rd` 的下一拍有效，`dval` 同時拉高）。
- `empty`、`full`、`afull`、`aempty` 都是暫存輸出，比 `count` 晚一拍。
- 寫滿 / 讀空時忽略操作，`over` / `under` 指示。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只改變本模組自己邏輯的條件：定義了 `SIMULATION`。

設定值：

- `SIMULATION`：各板級都未定義

### `RST_SYNC`

`"TRUE"` 時指標、計數與旗標暫存器使用同步 reset（`always @(posedge clk)`），否則使用非同步 reset。

只改變本模組自己邏輯的條件：`RST_SYNC == "TRUE"`、以上條件都不成立（`else`）。

設定值：

- `RST_SYNC` 預設 `"TRUE"`

### `BUF_DEPTH` / `MEM_STYLE`

| 條件 | 記憶體 |
|---|---|
| `MEM_STYLE == "LUT"`，或 `"AUTO"` 且 `BUF_DEPTH < 128` | `DISTRIBUTED_RAM`：`lut_mem` |
| `MEM_STYLE == "BLOCK"`，或 `"AUTO"` 且 `BUF_DEPTH >= 128` | `BLOCK_RAM`：`blk_mem` |

只改變本模組自己邏輯的條件：`((BUF_DEPTH < 128) && (MEM_STYLE == "AUTO")) || MEM_STYLE == "LUT"`、`((BUF_DEPTH >= 128) && (MEM_STYLE == "AUTO")) || MEM_STYLE == "BLOCK"`、以上條件都不成立（`else`）。

設定值：

- `MEM_STYLE` 預設 `"BLOCK"`
- `ctrl_bus_evt_int` 的 `u_ctrl_evt_fifo` 傳入 `"BLOCK"`
- `axis_buffer` 的 `axis_buffer_sc` 傳入 `"BLOCK"`
- `moving_avg` 的 `dly_buffer` 傳入 `"AUTO"`
- `roce_ack` 的 `err_fifo` 傳入 `"LUT"`
- `axis_buffer_tx` 的 `axis_buffer_sc` 傳入 `"BLOCK"`
- `uart_ctrl_fsm` 的 `tx_fifo` 傳入 `"BLOCK"`
- `uart_ctrl_fsm` 的 `rx_fifo` 傳入 `"BLOCK"`

## 相關

被誰使用：[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`u_ctrl_evt_fifo`）；[`axis_buffer`](axis_buffer.md)（`axis_buffer_sc`、`latency_buffer`）；[`moving_avg`](moving_avg.md)（`dly_buffer`）；[`roce_ack`](../rx_parser/roce_ack.md)（`err_fifo`）；[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`dest_buffer`、`ptp_del_req_buffer`）；[`rx_parser`](../rx_parser/README.md)（`ipv4_buffer`、`fcs_buffer`、`hdr_buffer`）；[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`axis_buffer_sc`）；[`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)（`tx_fifo`、`rx_fifo`）
