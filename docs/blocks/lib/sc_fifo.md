# `sc_fifo`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`sc_fifo`**（`ipv4_buffer`）

## 功能綜觀

單時脈 FIFO：讀寫同一時脈，提供 full / empty、almost-full / almost-empty、筆數與溢位、欠位旗標；記憶體樣式依 `MEM_STYLE` 與深度選擇。

原始碼：[`fpga/nv_hsb_ip/misc/sc_fifo.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv)（211 行）。分類：緩衝・記憶體。

## 方塊圖

[![sc_fifo block view](sc_fifo.svg)](sc_fifo.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 內部運作

單時脈 FIFO：`wr_en = wr & ~full` 時寫 `mem[wr_ptr]`、指標前進；`rd_en = rd & ~empty` 時讀出 `dout`，下一拍 `dval`。`count` 是目前筆數；`full` / `empty` / `afull` / `aempty` 都是暫存器輸出，由「下一拍的筆數」加上這拍是否還在讀寫算出，不會有組合路徑。依參數選擇記憶體樣式（LUT / block RAM / 一般）與同步或非同步 reset。`over` / `under` 標出滿時寫、空時讀的錯誤請求。

### `sc_fifo`

- 深度向上取 2 的冪次；`dout` 是暫存輸出（`rd` 的下一拍有效，`dval` 同時拉高）。
- `empty`、`full`、`afull`、`aempty` 都是暫存輸出，比 `count` 晚一拍。
- 寫滿 / 讀空時忽略操作，`over` / `under` 指示。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `SIMULATION`：[L60–L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L60-L64)

設定值：

- `SIMULATION`：各板級都未定義

### `RST_SYNC`

`"TRUE"` 時指標、計數與旗標暫存器使用同步 reset（`always @(posedge clk)`），否則使用非同步 reset。

只有宣告、assign 或 always 的分支：

- `RST_SYNC == "TRUE"`：[L67–L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L67-L84)、[L121–L138](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L121-L138)
- 以上條件都不成立（`else`）：[L85–L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L85-L102)、[L139–L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L139-L156)

設定值：

- `RST_SYNC` 預設 `"TRUE"`

### `BUF_DEPTH` / `MEM_STYLE`

| 條件 | 記憶體 |
|---|---|
| `MEM_STYLE == "LUT"`，或 `"AUTO"` 且 `BUF_DEPTH < 128` | `DISTRIBUTED_RAM`：`lut_mem` |
| `MEM_STYLE == "BLOCK"`，或 `"AUTO"` 且 `BUF_DEPTH >= 128` | `BLOCK_RAM`：`blk_mem` |

只有宣告、assign 或 always 的分支：

- `((BUF_DEPTH < 128) && (MEM_STYLE == "AUTO")) || MEM_STYLE == "LUT"`：[L175–L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L175-L185)
- `((BUF_DEPTH >= 128) && (MEM_STYLE == "AUTO")) || MEM_STYLE == "BLOCK"`：[L186–L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L186-L196)
- 以上條件都不成立（`else`）：[L197–L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L197-L206)

設定值：

- `MEM_STYLE` 預設 `"BLOCK"`
- `ctrl_bus_evt_int` 的 `u_ctrl_evt_fifo` 傳入 `"BLOCK"`
- `axis_buffer` 的 `axis_buffer_sc` 傳入 `"BLOCK"`
- `moving_avg` 的 `dly_buffer` 傳入 `"AUTO"`
- `roce_ack` 的 `err_fifo` 傳入 `"LUT"`
- `axis_buffer_tx` 的 `axis_buffer_sc` 傳入 `"BLOCK"`
- `uart_ctrl_fsm` 的 `tx_fifo` 傳入 `"BLOCK"`
- `uart_ctrl_fsm` 的 `rx_fifo` 傳入 `"BLOCK"`

## 參考

<details markdown="1"><summary>參數（7）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `16` |  |
| `FIFO_DEPTH` | `512` |  |
| `ALMOST_FULL` | `FIFO_DEPTH-4` |  |
| `ALMOST_EMPTY` | `4` |  |
| `SYNC_DEPTH` | `2` |  |
| `RST_SYNC` | `"TRUE"` | "TRUE"\|"FALSE" |
| `MEM_STYLE` | `"BLOCK"` | "LUT"\|"BLOCK" |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md) | [`u_ctrl_evt_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L313) | `DATA_WIDTH = W_FIFO`、`FIFO_DEPTH = W_EVENT`、`MEM_STYLE = "BLOCK"` |
| [`axis_buffer`](axis_buffer.md) | [`axis_buffer_sc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L178) | `DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = "BLOCK"` |
| [`axis_buffer`](axis_buffer.md) | [`latency_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv#L433) | `DATA_WIDTH = LATENCY_CNT_WIDTH`、`FIFO_DEPTH = 8` |
| [`moving_avg`](moving_avg.md) | [`dly_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv#L135) | `DATA_WIDTH = W_DATA`、`FIFO_DEPTH = AVG_DEPTH`、`ALMOST_FULL = AVG_DEPTH - 2`、`ALMOST_EMPTY = 2`、`MEM_STYLE = "AUTO"` |
| [`roce_ack`](../rx_parser/roce_ack.md) | [`err_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L415) | `DATA_WIDTH = 1`、`FIFO_DEPTH = META_FIFO_DEPTH`、`MEM_STYLE = "LUT"` |
| [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) | [`dest_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L211) | `DATA_WIDTH = TOTAL_TX`、`FIFO_DEPTH = 31` |
| [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) | [`ptp_del_req_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L764) | `DATA_WIDTH = NUM_SENSOR`、`FIFO_DEPTH = NUM_SENSOR*2` |
| [`rx_parser`](../rx_parser/README.md) | [`ipv4_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L384) | `DATA_WIDTH = 1`、`FIFO_DEPTH = META_FIFO_DEPTH` |
| [`rx_parser`](../rx_parser/README.md) | [`fcs_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L404) | `DATA_WIDTH = 2`、`FIFO_DEPTH = META_FIFO_DEPTH` |
| [`rx_parser`](../rx_parser/README.md) | [`hdr_buffer`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L570) | `DATA_WIDTH = AXI_HDR_WIDTH`、`FIFO_DEPTH = META_FIFO_DEPTH` |
| [`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md) | [`axis_buffer_sc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L193) | `DATA_WIDTH = FIFO_DWIDTH`、`FIFO_DEPTH = BUF_DEPTH`、`ALMOST_FULL = ALMOST_FULL_DEPTH`、`ALMOST_EMPTY = ALMOST_EMPTY_DEPTH`、`MEM_STYLE = "BLOCK"` |
| [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md) | [`tx_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L263) | `DATA_WIDTH = 8`、`FIFO_DEPTH = FIFO_DEPTH`、`ALMOST_FULL = FIFO_DEPTH-1`、`ALMOST_EMPTY = 1`、`MEM_STYLE = "BLOCK"` |
| [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md) | [`rx_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L318) | `DATA_WIDTH = 8`、`FIFO_DEPTH = FIFO_DEPTH`、`ALMOST_FULL = FIFO_DEPTH-1`、`ALMOST_EMPTY = 1`、`MEM_STYLE = "BLOCK"` |

</details>

<details markdown="1"><summary>埠（14）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `wr` | 輸入 | 1 |
| `din` | 輸入 | `[DATA_WIDTH-1:0]` |
| `full` | 輸出 | 1 |
| `afull` | 輸出 | 1 |
| `over` | 輸出 | 1 |
| `rd` | 輸入 | 1 |
| `dout` | 輸出 | `[DATA_WIDTH-1:0]` |
| `dval` | 輸出 | 1 |
| `empty` | 輸出 | 1 |
| `aempty` | 輸出 | 1 |
| `under` | 輸出 | 1 |
| `count` | 輸出 | `[ADDR_WIDTH-1:0]` |

</details>

被誰使用：[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`u_ctrl_evt_fifo`）；[`axis_buffer`](axis_buffer.md)（`axis_buffer_sc`、`latency_buffer`）；[`moving_avg`](moving_avg.md)（`dly_buffer`）；[`roce_ack`](../rx_parser/roce_ack.md)（`err_fifo`）；[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`dest_buffer`、`ptp_del_req_buffer`）；[`rx_parser`](../rx_parser/README.md)（`ipv4_buffer`、`fcs_buffer`、`hdr_buffer`）；[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`axis_buffer_sc`）；[`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)（`tx_fifo`、`rx_fifo`）
