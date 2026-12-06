# `s_apb_reg`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`s_apb_reg`**（`u_reg_map`）

## 功能綜觀

APB slave 暫存器組：`N_CTRL` 個控制字（APB 可讀寫）與 `N_STAT` 個狀態字（唯讀），幾乎每個模組都用它當暫存器。依 APB 與使用端時脈的關係（同一時脈、同源、不同源）選擇直接連線、打一拍或 `reg_cdc` 跨時脈。

原始碼：[`fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv)（220 行）。分類：控制・暫存器（APB）。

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
| 本層邏輯「本層邏輯」 | — | APB 控制暫存器本體：在 APB 時脈（`i_aclk`）下… |

### `u_ctrl_cdc`（reg_cdc）

時脈不同源時（非 `SAME_CLK` 也非 `SYNC_CLK`）的跨時脈暫存器：控制字以 APB 寫入事件為更新點送到使用端時脈；狀態字每拍從使用端時脈送回 APB 時脈。

- 輸入來自：本層邏輯「本層邏輯」（reg_ctrl、reg_wdval）
- 輸出送往：本模組的輸出埠（o_ctrl）
- 參數：`REG_RST_VALUE = RST_VAL[i*32+:32]`
- 所在區塊：for（i<N_CTRL）；else
- 原始碼：[L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L173-L175)

### `u_ctrl_cdc`（reg_cdc）

時脈不同源時（非 `SAME_CLK` 也非 `SYNC_CLK`）的跨時脈暫存器：控制字以 APB 寫入事件為更新點送到使用端時脈；狀態字每拍從使用端時脈送回 APB 時脈。

- 輸入來自：本模組的輸入埠（i_stat）
- 所在區塊：for（i<N_STAT）；else
- 原始碼：[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L203)

### 本層邏輯「本層邏輯」

APB 控制暫存器本體：在 APB 時脈（`i_aclk`）下，寫入且位址合法（`!reg_addrerr`）時把 `reg_wdata` 寫進 `reg_ctrl[reg_addr]`，同時 `reg_wdval` 拉一拍；reset 值來自參數 `RST_VAL` 的每 32 bit。`reg_ready` 在任何讀寫後一拍回應 APB。控制值再送到 `u_ctrl_cdc` 搬到使用端時脈（`i_pclk`）；同時脈設定下則直接用 `reg_ctrl_q` 打一拍輸出成 `o_ctrl`。

- 輸出送往：`u_ctrl_cdc`（reg_ctrl、reg_wdval）
- 詳細說明：[本層邏輯](s_apb_reg-logic.md)

## 運作細節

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

因為每個暫存器各自跨時脈，同一模組的多個控制暫存器在模組端不一定同時更新。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `SAME_CLK` / `SYNC_CLK`

每個 control / status 暫存器依時脈關係產生不同的跨域方式：

| 條件 | control（APB → `i_pclk`） | status（`i_pclk` → APB） |
|---|---|---|
| `SAME_CLK` | 直接連線 | 直接連線 |
| `SYNC_CLK`（非 `SAME_CLK`） | 在 `i_pclk` 打一拍（reset 值 `RST_VAL`） | 在 `i_aclk` 打一拍 |
| 其他 | `reg_cdc`，以 `reg_wdval` 為更新事件 | `reg_cdc`，每拍更新（`i_a_val = 1`） |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 以上條件都不成立（`else`） | `u_ctrl_cdc`（reg_cdc） | [L172–L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L172-L185) |
| 以上條件都不成立（`else`） | `u_ctrl_cdc`（reg_cdc） | [L202–L215](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L202-L215) |

只有宣告、assign 或 always 的分支：

- `SAME_CLK`：[L159–L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L159-L161)、[L192–L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L192-L194)
- `SYNC_CLK`：[L161–L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L161-L172)、[L194–L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L194-L202)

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

## 參考

<details markdown="1"><summary>參數（8）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_CTRL` | `8` |  |
| `N_STAT` | `4` |  |
| `W_OFST` | `8` |  |
| `R_TOTL` | `(2**W_OFST)/4` | Total Reg Range |
| `R_CTRL` | `R_TOTL/2` |  |
| `SYNC_CLK` | `0` |  |
| `SAME_CLK` | `0` |  |
| `RST_VAL` | `'0` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L110) | `N_CTRL = ctrl_evt_nctrl`、`N_STAT = ctrl_evt_nstat`、`W_OFST = w_ofst`、`SYNC_CLK = SYNC_CLK` |
| [`data_gen`](../data_gen/README.md) | [`u_s_data_gen_apb_reg`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L105) | `N_CTRL = sen_rx_data_gen_nctrl`、`N_STAT = sen_rx_data_gen_nstat`、`W_OFST = w_ofst`、`R_CTRL = 48` |
| [`dp_pkt_top`](../dp_pkt_top/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L131) | `N_CTRL = dp_pkt_nctrl`、`N_STAT = dp_pkt_nstat`、`W_OFST = w_ofst`、`RST_VAL = RST_VAL`、`SYNC_CLK = SYNC_CLK` |
| [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L80) | `N_CTRL = ecb_nctrl`、`N_STAT = ecb_nstat`、`W_OFST = w_ofst`、`SYNC_CLK = SYNC_CLK` |
| [`eth_pkt`](../eth_pkt/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L64) | `N_CTRL = eth_pkt_nctrl`、`N_STAT = eth_pkt_nstat`、`W_OFST = w_ofst`、`SYNC_CLK = SYNC_CLK` |
| [`glb_ctrl_top`](../glb_ctrl_top/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L86) | `N_CTRL = glb_nctrl`、`N_STAT = glb_nstat_with_uuid`、`W_OFST = w_ofst`、`RST_VAL = RST_VAL`、`SYNC_CLK = SYNC_CLK` |
| [`i2c_ctrl_fsm`](../i2c_ctrl_fsm/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L65) | `N_CTRL = 6`、`N_STAT = 1`、`W_OFST = w_ofst`、`RST_VAL = RST_VAL`、`SAME_CLK = 1` |
| [`packetizer_top`](../packetizer_top/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L90) | `N_CTRL = pack_nctrl`、`N_STAT = pack_nstat`、`W_OFST = w_ofst` |
| [`ptp_top`](../ptp_top/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L202) | `N_CTRL = ptp_nctrl`、`N_STAT = ptp_nstat`、`W_OFST = w_ofst`、`RST_VAL = RST_VAL`、`SYNC_CLK = SYNC_CLK` |
| [`bridge_pkt_proc`](../bridge_pkt_proc/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/bridge_pkt_proc.sv#L117) | `N_CTRL = bridge_nctrl`、`N_STAT = bridge_nstat`、`W_OFST = w_ofst`、`SYNC_CLK = SYNC_CLK` |
| [`rx_parser`](../rx_parser/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L172) | `N_CTRL = inst_dec_nctrl`、`N_STAT = inst_dec_nstat`、`W_OFST = w_ofst`、`RST_VAL = RST_VAL`、`SYNC_CLK = SYNC_CLK` |
| [`tx_stream_buffer`](../tx_stream_buffer/README.md) | [`u_sensor_tx_data_regs`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/tx_stream_buffer.sv#L121) | `N_CTRL = N_CTRL_REG`、`N_STAT = N_STAT_REG` |
| [`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi_ctrl_fsm.sv#L53) | `N_CTRL = 5`、`N_STAT = 1`、`W_OFST = w_ofst`、`SAME_CLK = 1` |
| [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md) | [`u_reg_map`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L70) | `N_CTRL = 5`、`N_STAT = 2`、`W_OFST = 8`、`SAME_CLK = 1` |

</details>

<details markdown="1"><summary>連線明細（3）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `u_ctrl_cdc` | i_stat | `i_stat` |
| `u_ctrl_cdc` | `其他（輸出）` | o_ctrl | `o_ctrl` |
| `本層邏輯` | `u_ctrl_cdc` | reg_ctrl、reg_wdval | `reg_ctrl`、`reg_wdval` |

</details>

<details markdown="1"><summary>埠（8）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `o_ctrl` | 輸出 | `[W_DATA-1:0]` |
| `i_stat` | 輸入 | `[W_DATA-1:0]` |

</details>

被誰使用：[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`u_reg_map`）；[`data_gen`](../data_gen/README.md)（`u_s_data_gen_apb_reg`）；[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_reg_map`）；[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`u_reg_map`）；[`eth_pkt`](../eth_pkt/README.md)（`u_reg_map`）；[`glb_ctrl_top`](../glb_ctrl_top/README.md)（`u_reg_map`）；[`i2c_ctrl_fsm`](../i2c_ctrl_fsm/README.md)（`u_reg_map`）；[`packetizer_top`](../packetizer_top/README.md)（`u_reg_map`）；[`ptp_top`](../ptp_top/README.md)（`u_reg_map`）；[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_reg_map`）；[`rx_parser`](../rx_parser/README.md)（`u_reg_map`）；[`tx_stream_buffer`](../tx_stream_buffer/README.md)（`u_sensor_tx_data_regs`）；[`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md)（`u_reg_map`）；[`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)（`u_reg_map`）
