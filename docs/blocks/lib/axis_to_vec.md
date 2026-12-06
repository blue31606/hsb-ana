# `axis_to_vec`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`axis_to_vec`**（`axis_to_hdr`）

## 功能綜觀

把一個 AXIS 封包（或其開頭）收集成一個寬向量，完成時輸出 `o_valid` 與 byte 數；常用來取出 header 欄位。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv)（196 行）。分類：封包資料路徑。

## 方塊圖

[![axis_to_vec block view](axis_to_vec.svg)](axis_to_vec.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 內部運作

把一個 AXI-Stream 封包收成一個寬向量。第 `cnt` 拍的資料寫進 `data_buffer[cnt]`，`byte_cnt` 累加 `tkeep` 的 1 數。狀態機：`A2V_IDLE` 收資料；收滿 `D_CYCLES` 拍或看到 `tlast` 時，向量完成並拉 `o_valid`——`A2V_WAIT`（滿了但封包還沒完）或 `A2V_HOLD`（封包結束，等使用端）；使用端處理完回 `i_done` 後清除 buffer 回 IDLE；若使用端在封包還沒結束時就 done，進 `A2V_DONE` 丟掉其餘 beat 直到 `tlast`。封包短到第一拍就是 `tlast` 且 `i_done` 已成立時走 `early_pkt` 捷徑。`o_busy` 表示向量還沒被消化。

### `axis_to_vec`

把封包前 `DATA_WIDTH` bit 收成向量；第 `i` 個 beat 放在 `[i×AXI_DWIDTH +: AXI_DWIDTH]`（低位是封包開頭）。收滿或封包提早結束的下一拍 `o_valid` 脈衝。狀態：`IDLE → WAIT（收滿）→ DONE（等 tlast）`。封包結束後清除高位，所以短封包的未收部分讀到 0。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `i == 0`（generate 迴圈內）

在 `D_CYCLES` 個 `data_buffer` 的 generate 迴圈中：第 0 個 buffer 只在 `cnt == 0` 時載入新資料，不受 `clear_r` 影響；其餘 buffer 在 `clear_r` 時清 0，否則在 `cnt == i` 時載入。

只有宣告、assign 或 always 的分支：

- `i == 0`：[L70–L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L70-L79)
- 以上條件都不成立（`else`）：[L80–L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L80-L94)

### `AXI_DWIDTH` / `DATA_WIDTH`

`DATA_WIDTH < AXI_DWIDTH` 時向量只取第一拍的低 `DATA_WIDTH` 位，位元組數由該範圍的 tkeep 計數；否則由多拍資料累積成向量。

只有宣告、assign 或 always 的分支：

- `DATA_WIDTH < AXI_DWIDTH`：[L177–L180](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L177-L180)
- 以上條件都不成立（`else`）：[L181–L186](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_to_vec.sv#L181-L186)

設定值：

- `AXI_DWIDTH` 預設 `64`
- `bootp` 的 `axis_to_ciaddr` 傳入 `AXI_DWIDTH`
- `ptp_ingress` 的 `axis_to_ptp` 傳入 `AXI_DWIDTH`
- `routing_table` 的 `axis_to_destmac` 傳入 `W_DATA`
- `arp_ping_pkt_proc` 的 `axis_to_ciaddr` 傳入 `AXI_DWIDTH`
- `rx_parser` 的 `axis_to_hdr` 傳入 `AXI_DWIDTH`
- `DATA_WIDTH` 預設 `288`
- `bootp` 的 `axis_to_ciaddr` 傳入 `496`
- `ptp_ingress` 的 `axis_to_ptp` 傳入 `PTP_INGRESS_WIDTH`
- `routing_table` 的 `axis_to_destmac` 傳入 `128`
- `arp_ping_pkt_proc` 的 `axis_to_ciaddr` 傳入 `HDR_BYTES*8`
- `rx_parser` 的 `axis_to_hdr` 傳入 `HDR_BYTES*8`

## 參考

<details markdown="1"><summary>參數（2）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `DATA_WIDTH` | `288` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`bootp`](../rx_ls_parser/bootp.md) | [`axis_to_ciaddr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L427) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = 496` |
| [`ptp_ingress`](../ptp_top/ptp_ingress.md) | [`axis_to_ptp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L159) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = PTP_INGRESS_WIDTH` |
| [`routing_table`](../routing_table/README.md) | [`axis_to_destmac`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L71) | `AXI_DWIDTH = W_DATA`、`DATA_WIDTH = 128` |
| [`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md) | [`axis_to_ciaddr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/arp_ping_pkt_proc.sv#L114) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = HDR_BYTES*8` |
| [`rx_parser`](../rx_parser/README.md) | [`axis_to_hdr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L219) | `AXI_DWIDTH = AXI_DWIDTH`、`DATA_WIDTH = HDR_BYTES*8` |

</details>

<details markdown="1"><summary>埠（13）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | 1 |
| `i_axis_rx_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `i_done` | 輸入 | 1 |
| `o_data` | 輸出 | `[DATA_WIDTH-1:0]` |
| `o_valid` | 輸出 | 1 |
| `o_busy` | 輸出 | 1 |
| `o_byte_cnt` | 輸出 | `[CNT_WIDTH-1:0]` |

</details>

被誰使用：[`bootp`](../rx_ls_parser/bootp.md)（`axis_to_ciaddr`）；[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`axis_to_ptp`）；[`routing_table`](../routing_table/README.md)（`axis_to_destmac`）；[`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md)（`axis_to_ciaddr`）；[`rx_parser`](../rx_parser/README.md)（`axis_to_hdr`）
