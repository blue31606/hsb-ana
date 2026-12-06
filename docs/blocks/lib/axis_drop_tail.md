# `axis_drop_tail`

位置：[`HOLOLINK_top`](../README.md) › [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md) › **`axis_drop_tail`**（`stx_axis_drop_tail`）

## 功能綜觀

去掉每個封包最後 `DROP_WIDTH` 位元（例如 FCS、ICRC）：資料延遲幾拍，看到 `tlast` 時就能決定尾端位置，修正最後一拍的 `tkeep` 與 `tlast`。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv)（172 行）。分類：封包資料路徑。

## 方塊圖

[![axis_drop_tail block view](axis_drop_tail.svg)](axis_drop_tail.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 內部運作

把每個封包最後 `DROP_BYTES` 個 byte（例如 FCS）去掉。資料先經 `DROP_CYCLES` 級管線延遲（`reg_axis_*`），等到看到輸入的 `tlast` 時就知道尾端在哪：用輸入 `tkeep` 右移 `DROP_MOD` 算出新的最後一拍 `tkeep`（`tkeep_calc`），並由 `tlast_seen` 的移位樣式決定輸出 `tlast` 提早落在哪一拍。若要去掉的 byte 剛好佔滿一整拍（`drop_full_cycle`），那一拍的 `tvalid` 被拿掉，`tlast` 移到前一拍並改用 `tkeep_remaining`。前一包的 `tlast` 還在管線裡時又來新包的 `tlast`，就先記成 `tlast_pending` / `tkeep_pending`，等前一包離開再處理，所以背對背的短封包也正確。

### `axis_drop_tail`

去掉尾端 `DROP_WIDTH` bit。用 `⌈DROP_WIDTH/DWIDTH⌉ + 1` 級延遲線，看到 `tlast` 後回頭調整最後一兩拍的 `tkeep` / `tlast`；最後一拍全部屬於被丟的部分時整拍不送。**沒有 `tready`**。

## 參考

<details markdown="1"><summary>參數（4）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DROP_WIDTH` | `32` |  |
| `DWIDTH` | `64` |  |
| `W_USER` | `1` |  |
| `W_KEEP` | `DWIDTH/8` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md) | [`stx_axis_drop_tail`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L103) | `DROP_WIDTH = 32`、`DWIDTH = AXI_DWIDTH`、`W_USER = DEST_USER_WIDTH` |

</details>

<details markdown="1"><summary>埠（12）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_rx_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tx_tkeep` | 輸出 | `[W_KEEP-1:0]` |

</details>

被誰使用：[`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md)（`stx_axis_drop_tail`）
