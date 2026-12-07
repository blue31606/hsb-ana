# `vec_to_axis`

位置：[`HOLOLINK_top`](../README.md) › [`pause_gen`](../pause_gen/README.md) › **`vec_to_axis`**（`pause_to_axis`）

## 功能綜觀

**把一個固定長度的向量轉成 AXIS 封包：`trigger` 上升沿啟動，資料佔若干拍，必要時補 padding 到最小長度。**

## 方塊圖

[![vec_to_axis block view](vec_to_axis.svg)](vec_to_axis.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

**把一個固定長度的向量送成 AXI-Stream 封包。** `trigger` 上升沿啟動：資料佔 `D_CYCLES` 拍，必要時再補 `P_CYCLES - D_CYCLES` 拍 padding。狀態機 AXI_SEND（送資料，下游 ready 才前進）→ AXI_PAD（補零）→ AXI_PAD_LAST / AXI_LAST（最後一拍拉 `tlast`，`tkeep` 用參數 `TKEEP_VAL`）→ AXI_IDLE。`is_busy` 從觸發那拍到最後一拍被接受為止都是 1。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>1 組條件：REG_DATA</summary>

### `REG_DATA`

`REG_DATA = 1` 時，在 `AXI_IDLE` 狀態把輸入向量鎖存到 `r_data`，之後各拍從鎖存值切出；`0` 時直接使用輸入向量。

**只改變本模組自己邏輯的條件**：`REG_DATA`、以上條件都不成立（`else`）。

設定值：

- `REG_DATA` 預設 `1`
- `ctrl_bus_evt_int` 的 `int_to_axis` 傳入 `0`
- `arp_ping_pkt_proc` 的 `hdr_to_axis` 傳入 `0`

</details>

## 相關

被誰使用：[`bootp`](../rx_ls_parser/bootp.md)（`bootp_to_axis`、`bootp_vend_to_axis`）；[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`int_to_axis`）；[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`ecb_to_axis_rdresp`、`ecb_to_axis_roce_hdr`）；[`roce_ack`](../rx_parser/roce_ack.md)（`roce_ack_to_axis`）；[`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md)（`hdr_to_axis`）；[`pause_gen`](../pause_gen/README.md)（`pause_to_axis`）
