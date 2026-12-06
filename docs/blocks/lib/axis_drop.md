# `axis_drop`

位置：[`HOLOLINK_top`](../README.md) › [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md) › **`axis_drop`**（`stx_axis_drop`）

## 功能綜觀

去掉每個封包開頭 `DROP_WIDTH` 位元（例如 header），其餘資料往前對齊後輸出；`tuser` 可跟著資料走。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_drop.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop.sv)（176 行）。分類：封包資料路徑。

## 方塊圖

[![axis_drop block view](axis_drop.svg)](axis_drop.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 內部運作

### `axis_drop`

去掉開頭 `DROP_WIDTH` bit。`VAL_BITS = DROP_WIDTH mod DWIDTH`；之後每個輸出 beat = `{本拍[VAL_BITS-1:0], 前一拍[DWIDTH-1:VAL_BITS]}`，最後可能多送一拍（`SEND_PAD`）。輸出是組合邏輯，`tready` 直接傳遞。

去掉每個封包**開頭**的 `DROP_WIDTH` bit，後面的資料往前補齊（與 `axis_drop_tail` 去尾端相對）。

- 狀態機：封包第一拍起進 `STATE_DROP`，被丟的拍不輸出；丟完後進 `STATE_SEND`，每拍輸出「本拍低 `VAL_BITS` + 上一拍剩下的高位」；`DROP_WIDTH` 剛好是整拍時走 `STATE_SEND_EVEN` 直接搬。
- 最後一拍：原資料往前移之後若還有剩（`tkeep_final` 上半不為 0），多送一拍 `STATE_SEND_PAD`；`tkeep` 依移動的 byte 數重算。
- 只有封包長於 `DROP_WIDTH` 時才有輸出；只有一拍的封包整包丟掉。

| 使用處 | `DROP_WIDTH` | 用途 |
|---|---|---|
| `ptp_ingress` | 14 × 8 | 去掉 Ethernet header（14 byte），留下 PTP 訊息本體給 `axis_to_ptp` 解析 |
| `roce_icrc` | 6 × 8 | 去掉目的 MAC（6 byte），剩下的來源 MAC + EtherType 正好 8 byte，接著被 `axis_mask` 蓋成全 1 |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `DWIDTH` / `VAL_BITS`

`VAL_BITS == DWIDTH`（保留部分剛好是整拍）時，狀態機在丟棄 `DROP_CYCLES` 拍後進入 `STATE_SEND_EVEN` 直接輸出輸入資料；否則需把前後兩拍拼接後輸出。

只有宣告、assign 或 always 的分支：

- `VAL_BITS == DWIDTH`：[L118–L123](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop.sv#L118-L123)
- 以上條件都不成立（`else`）：[L124–L131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop.sv#L124-L131)

設定值：

- `DWIDTH` 預設 `64`
- `ptp_ingress` 的 `ptp_axis_drop` 傳入 `AXI_DWIDTH`
- `roce_icrc` 的 `axis_drop_hdr` 傳入 `W_DATA`
- `sensor_tx_pkt_proc` 的 `stx_axis_drop` 傳入 `AXI_DWIDTH`

## 參考

<details markdown="1"><summary>參數（4）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DROP_WIDTH` | `32` |  |
| `DWIDTH` | `64` |  |
| `W_KEEP` | `DWIDTH/8` |  |
| `W_USER` | `1` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_ingress`](../ptp_top/ptp_ingress.md) | [`ptp_axis_drop`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L96) | `DROP_WIDTH = 14*8`、`DWIDTH = AXI_DWIDTH`、`W_USER = W_USER` |
| [`roce_icrc`](roce_icrc.md) | [`axis_drop_hdr`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L87) | `DROP_WIDTH = 6*8`、`DWIDTH = W_DATA` |
| [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md) | [`stx_axis_drop`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L81) | `DROP_WIDTH = HDR_BYTES*8`、`DWIDTH = AXI_DWIDTH`、`W_USER = DEST_USER_WIDTH` |

</details>

<details markdown="1"><summary>埠（14）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_rx_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

</details>

被誰使用：[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`ptp_axis_drop`）；[`roce_icrc`](roce_icrc.md)（`axis_drop_hdr`）；[`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md)（`stx_axis_drop`）
