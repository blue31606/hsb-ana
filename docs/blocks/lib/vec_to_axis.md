# `vec_to_axis`

位置：[`HOLOLINK_top`](../README.md) › [`pause_gen`](../pause_gen/README.md) › **`vec_to_axis`**（`pause_to_axis`）

## 功能綜觀

把一個固定長度的向量轉成 AXIS 封包：`trigger` 上升沿啟動，資料佔若干拍，必要時補 padding 到最小長度。

原始碼：[`fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv)（152 行）。分類：資料路徑・緩衝。

## 方塊圖

[![vec_to_axis block view](vec_to_axis.svg)](vec_to_axis.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 內部運作

把一個固定長度的向量送成 AXI-Stream 封包。`trigger` 上升沿啟動：資料佔 `D_CYCLES` 拍，必要時再補 `P_CYCLES - D_CYCLES` 拍 padding。狀態機 AXI_SEND（送資料，下游 ready 才前進）→ AXI_PAD（補零）→ AXI_PAD_LAST / AXI_LAST（最後一拍拉 `tlast`，`tkeep` 用參數 `TKEEP_VAL`）→ AXI_IDLE。`is_busy` 從觸發那拍到最後一拍被接受為止都是 1。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `REG_DATA`

`REG_DATA = 1` 時，在 `AXI_IDLE` 狀態把輸入向量鎖存到 `r_data`，之後各拍從鎖存值切出；`0` 時直接使用輸入向量。

只有宣告、assign 或 always 的分支：

- `REG_DATA`：[L67–L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L67-L71)
- 以上條件都不成立（`else`）：[L72–L74](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/vec_to_axis.sv#L72-L74)

設定值：

- `REG_DATA` 預設 `1`
- `ctrl_bus_evt_int` 的 `int_to_axis` 傳入 `0`
- `arp_ping_pkt_proc` 的 `hdr_to_axis` 傳入 `0`

## 參考

<details markdown="1"><summary>參數（5）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `DATA_WIDTH` | `288` |  |
| `W_USER` | `1` |  |
| `PADDED_WIDTH` | `DATA_WIDTH` |  |
| `REG_DATA` | `1` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`bootp`](../rx_ls_parser/bootp.md) | [`bootp_to_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L321) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = 272`、`PADDED_WIDTH = (300-64)*8` |
| [`bootp`](../rx_ls_parser/bootp.md) | [`bootp_vend_to_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L381) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = BOOTP_VEND_DATA_WIDTH`、`PADDED_WIDTH = 64*8` |
| [`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md) | [`int_to_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_int.sv#L394) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = W_FIFO+16`、`PADDED_WIDTH = 18*8`、`REG_DATA = 0` |
| [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md) | [`ecb_to_axis_rdresp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L582) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = RESP_WIDTH*8` |
| [`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md) | [`ecb_to_axis_roce_hdr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L608) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = ROCE_HDR_WIDTH*8` |
| [`roce_ack`](../rx_parser/roce_ack.md) | [`roce_ack_to_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_ack.sv#L456) | `AXI_DWIDTH = W_DATA`、`W_USER = W_USER`、`DATA_WIDTH = RESP_BYTES*8` |
| [`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md) | [`hdr_to_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L214) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = HDR_BYTES*8`、`REG_DATA = 0` |
| [`pause_gen`](../pause_gen/README.md) | [`pause_to_axis`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/pause_gen.sv#L178) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = PAUSE_WIDTH`、`PADDED_WIDTH = 60*8` |

</details>

<details markdown="1"><summary>埠（12）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `trigger` | 輸入 | 1 |
| `data` | 輸入 | `[DATA_WIDTH-1:0]` |
| `tuser` | 輸入 | `[W_USER-1:0]` |
| `is_busy` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[(AXI_DWIDTH/8)-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

</details>

被誰使用：[`bootp`](../rx_ls_parser/bootp.md)（`bootp_to_axis`、`bootp_vend_to_axis`）；[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`int_to_axis`）；[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`ecb_to_axis_rdresp`、`ecb_to_axis_roce_hdr`）；[`roce_ack`](../rx_parser/roce_ack.md)（`roce_ack_to_axis`）；[`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md)（`hdr_to_axis`）；[`pause_gen`](../pause_gen/README.md)（`pause_to_axis`）
