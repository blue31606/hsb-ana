# `sensor_tx_pkt_proc`

位置：[`HOLOLINK_top`](../README.md) › **`sensor_tx_pkt_proc`**（`u_sensor_tx_pkt_proc`）

## 功能綜觀

host 往感測器（sensor TX）方向的封包前處理，整個 IP 一份，服務所有 host 埠。

`rx_parser` 送來的 RoCE 寫入封包在這裡去掉 header 與 ICRC，只留 payload；再依 BTH 目的 QP 的 [8:1] 把 payload 送到對應的 sensor TX 通道。

## 方塊圖

[![sensor_tx_pkt_proc block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `stx_axis_drop` | [`axis_drop`](../lib/axis_drop.md) | 每個 host 埠一份：去掉封包開頭 `HDR_BYTES` byte 的 header |
| `stx_axis_drop_tail` | [`axis_drop_tail`](../lib/axis_drop_tail.md) | 每個 host 埠一份：去掉封包最後 4 byte（ICRC）。 |
| 本層邏輯：依 QP 分流 | — | 依 BTH 的目的 QP 分流：`QP[8:1] == i + 1` 的封包送往第 i 個感測器 TX。 |

### `stx_axis_drop`（axis_drop）

每個 host 埠一份：去掉封包開頭 `HDR_BYTES` byte 的 header；目的 QP 的 [8:1] 放在 `tuser` 跟著資料往下走。

### `stx_axis_drop_tail`（axis_drop_tail）

每個 host 埠一份：去掉封包最後 4 byte（ICRC）。

### 本層邏輯：依 QP 分流

依 BTH 的目的 QP 分流：`QP[8:1] == i + 1` 的封包送往第 i 個感測器 TX。

詳細說明見「[依 QP 分流](sensor_tx_pkt_proc-logic.md)」。

## 運作機制

時脈：`host_clk`（HIF）。

### 帶著目的地走

`i_dest_info[k][56:49]`（= BTH dest QP 的 bit [8:1]）在去 header **之前**就放進 `tuser`，跟著每個 beat 穿過兩級去除邏輯。所以 demux 時看到的目的地一定屬於同一個封包。

### 去 header

[`axis_drop`](../lib/axis_drop.md#axis_drop)，`DROP_WIDTH = 54 × 8 = 432`。以 64-bit 為例：

- `DROP_CYCLES = 7`、`VAL_BITS = 432 mod 64 = 48`。
- 前 6 個 beat 整個丟掉；第 7 個 beat 的前 6 byte 是 header，後 2 byte 是 payload。
- 之後每個輸出 beat = `{本拍 [47:0], 前一拍 [63:48]}`，也就是把 payload 往前對齊 6 byte。
- 最後可能多一個 `STATE_SEND_PAD` beat 送出剩下的 byte。
- 輸出是組合邏輯（同一拍），`o_axis_rx_tready = i_axis_tx_tready`（這裡綁 1）。

### 去 ICRC

[`axis_drop_tail`](../lib/axis_drop_tail.md#axis_drop_tail)，去掉最後 4 byte。它是 `DROP_CYCLES = 2` 級的延遲線：看到 `tlast` 後回頭調整最後 1～2 個 beat 的 `tkeep` / `tlast`。如果最後一個 beat 只剩 ICRC，那個 beat 整個不送，`tlast` 提早到前一個 beat。

### Demux

```systemverilog
for (int j=0; j<NUM_HOST; j=j+1) begin
  if ((raw_axis_tuser[j] == (i+1)) && raw_axis_tvalid[j]) begin
    o_axis_tvalid[i] = raw_axis_tvalid[j];
    ...
```

- 感測器 `i` 收 `QP[8:1] == i + 1` 的封包：QP `0x002`/`0x003` → sensor 0，`0x004`/`0x005` → sensor 1，依此類推。
- `QP[8:1] == 0` 或超出 `NUM_SENSOR` 的封包沒有任何輸出，等於丟棄。
- 兩個 host 埠同一拍送給同一個感測器時，迴圈中 index 較大的 host 覆蓋較小的。**沒有仲裁**，資料會混在一起。

### 暫存器

無。

### 時序

![sensor_tx_pkt_proc 時序](../timing/sensor_tx_pkt_proc.svg)

64-bit、10 beat 輸入的示意。`H0`–`H5` 整拍丟掉，`H6|P` 是 header 與 payload 交界的 beat，`I` 是 ICRC。依 RTL 推導，未經模擬。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_sensor_tx_pkt_proc`）
