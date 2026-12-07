# `axis_drop`

位置：[`HOLOLINK_top`](../README.md) › [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md) › **`axis_drop`**（`stx_axis_drop`）

## 功能綜觀

**去掉每個封包開頭 `DROP_WIDTH` 位元（例如 header），其餘資料往前對齊後輸出；`tuser` 可跟著資料走。**

## 方塊圖

[![axis_drop block view](axis_drop.svg)](axis_drop.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

**去掉開頭 `DROP_WIDTH` bit。** `VAL_BITS = DROP_WIDTH mod DWIDTH`；之後每個輸出 beat = `{本拍[VAL_BITS-1:0], 前一拍[DWIDTH-1:VAL_BITS]}`，最後可能多送一拍（`SEND_PAD`）。輸出是組合邏輯，`tready` 直接傳遞。

去掉每個封包**開頭**的 `DROP_WIDTH` bit，後面的資料往前補齊（與 `axis_drop_tail` 去尾端相對）。

- **狀態機**：封包第一拍起進 `STATE_DROP`，被丟的拍不輸出；丟完後進 `STATE_SEND`，每拍輸出「本拍低 `VAL_BITS` + 上一拍剩下的高位」；`DROP_WIDTH` 剛好是整拍時走 `STATE_SEND_EVEN` 直接搬。
- **最後一拍**：原資料往前移之後若還有剩（`tkeep_final` 上半不為 0），多送一拍 `STATE_SEND_PAD`；`tkeep` 依移動的 byte 數重算。
- 只有封包長於 `DROP_WIDTH` 時才有輸出；只有一拍的封包整包丟掉。

| 使用處 | `DROP_WIDTH` | 用途 |
|---|---|---|
| `ptp_ingress` | 14 × 8 | 去掉 Ethernet header（14 byte），留下 PTP 訊息本體給 `axis_to_ptp` 解析 |
| `roce_icrc` | 6 × 8 | 去掉目的 MAC（6 byte），剩下的來源 MAC + EtherType 正好 8 byte，接著被 `axis_mask` 蓋成全 1 |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>1 組條件：DWIDTH / VAL_BITS</summary>

### `DWIDTH` / `VAL_BITS`

`VAL_BITS == DWIDTH`（保留部分剛好是整拍）時，狀態機在丟棄 `DROP_CYCLES` 拍後進入 `STATE_SEND_EVEN` 直接輸出輸入資料；否則需把前後兩拍拼接後輸出。

**只改變本模組自己邏輯的條件**：`VAL_BITS == DWIDTH`、以上條件都不成立（`else`）。

設定值：

- `DWIDTH` 預設 `64`
- `ptp_ingress` 的 `ptp_axis_drop` 傳入 `AXI_DWIDTH`
- `roce_icrc` 的 `axis_drop_hdr` 傳入 `W_DATA`
- `sensor_tx_pkt_proc` 的 `stx_axis_drop` 傳入 `AXI_DWIDTH`

</details>

## 相關

被誰使用：[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`ptp_axis_drop`）；[`roce_icrc`](roce_icrc.md)（`axis_drop_hdr`）；[`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md)（`stx_axis_drop`）
