# `sensor_tx_pkt_proc`

位置：[`HOLOLINK_top`](../README.md) › **`sensor_tx_pkt_proc`**（`u_sensor_tx_pkt_proc`）

## 功能綜觀

host 往感測器（sensor TX）方向的封包前處理，整個 IP 一份，服務所有 host 埠。

`rx_parser` 送來的 RoCE 寫入封包在這裡去掉 header 與 ICRC，只留 payload；再依 BTH 目的 QP 的 [8:1] 把 payload 送到對應的 sensor TX 通道。

原始碼：[`fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv)（149 行）。分類：封包資料路徑。

## 方塊圖

[![sensor_tx_pkt_proc block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `stx_axis_drop` | [`axis_drop`](../lib/axis_drop.md) | 每個 host 埠一份：去掉封包開頭 `HDR_BYTES` byte 的 header |
| `stx_axis_drop_tail` | [`axis_drop_tail`](../lib/axis_drop_tail.md) | 每個 host 埠一份：去掉封包最後 4 byte（ICRC）。 |
| 本層邏輯「demux」 | — | 依 BTH 的目的 QP 分流：`QP[8:1] == i + 1` 的封包送往第 i 個感測器 TX。 |

### `stx_axis_drop`（axis_drop）

每個 host 埠一份：去掉封包開頭 `HDR_BYTES` byte 的 header；目的 QP 的 [8:1] 放在 `tuser` 跟著資料往下走。

- 輸入來自：埠 `i_axis_*`（i_axis_*）；本模組的輸入埠（i_dest_info）
- 輸出送往：`stx_axis_drop_tail`（drp_axis_*）
- 參數：`DROP_WIDTH = HDR_BYTES*8`、`DWIDTH = AXI_DWIDTH`、`W_USER = DEST_USER_WIDTH`
- 所在區塊：for `gen_stx_pre_proc`（k<NUM_HOST）
- 原始碼：[L77](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L77-L81)

### `stx_axis_drop_tail`（axis_drop_tail）

每個 host 埠一份：去掉封包最後 4 byte（ICRC）。

- 輸入來自：`stx_axis_drop`（drp_axis_*）
- 輸出送往：本層邏輯「demux」（raw_axis_*）
- 參數：`DROP_WIDTH = 32`、`DWIDTH = AXI_DWIDTH`、`W_USER = DEST_USER_WIDTH`
- 所在區塊：for `gen_stx_pre_proc`（k<NUM_HOST）
- 原始碼：[L99](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L99-L103)

### 本層邏輯「demux」

依 BTH 的目的 QP 分流：`QP[8:1] == i + 1` 的封包送往第 i 個感測器 TX。

- 輸入來自：`stx_axis_drop_tail`（raw_axis_*）
- 輸出送往：埠 `o_axis_*`（o_axis_*）
- 詳細說明：[demux](sensor_tx_pkt_proc-logic.md)

## 運作細節

| 項目 | 值 |
|---|---|
| 原始碼 | [`sensor_tx/sensor_tx_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv)（148 行） |
| 實例 | [`HOLOLINK_top.sv#L1659`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1659) |
| 時脈 | `host_clk`（HIF） |

### 介面

| 方向 | 名稱 | 寬度 | 說明 |
|---|---|---|---|
| in | `i_axis_*[NUM_HOST]` | `AXI_DWIDTH` | `rx_parser.o_stx_axis_*`，**沒有 `tready`** |
| in | `i_dest_info[NUM_HOST]` | 72 | `rx_parser.o_dest_info`，與資料同拍有效 |
| out | `o_axis_*[NUM_SENSOR]` | `AXI_DWIDTH` | → `tx_stream_buffer[i]`，**沒有 `tready`**，`tuser` 固定 0 |

### 行為

#### 帶著目的地走

`i_dest_info[k][56:49]`（= BTH dest QP 的 bit [8:1]）在去 header **之前**就放進 `tuser`（[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L87)），跟著每個 beat 穿過兩級去除邏輯。所以 demux 時看到的目的地一定屬於同一個封包。

#### 去 header

[`axis_drop`](../lib/axis_drop.md#axis_drop)（[L77–L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L77-L96)），`DROP_WIDTH = 54 × 8 = 432`。以 64-bit 為例：

- `DROP_CYCLES = 7`、`VAL_BITS = 432 mod 64 = 48`。
- 前 6 個 beat 整個丟掉；第 7 個 beat 的前 6 byte 是 header，後 2 byte 是 payload。
- 之後每個輸出 beat = `{本拍 [47:0], 前一拍 [63:48]}`，也就是把 payload 往前對齊 6 byte。
- 最後可能多一個 `STATE_SEND_PAD` beat 送出剩下的 byte。
- 輸出是組合邏輯（同一拍），`o_axis_rx_tready = i_axis_tx_tready`（這裡綁 1）。

#### 去 ICRC

[`axis_drop_tail`](../lib/axis_drop_tail.md#axis_drop_tail)（[L99–L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L99-L116)），去掉最後 4 byte。它是 `DROP_CYCLES = 2` 級的延遲線：看到 `tlast` 後回頭調整最後 1～2 個 beat 的 `tkeep` / `tlast`。如果最後一個 beat 只剩 ICRC，那個 beat 整個不送，`tlast` 提早到前一個 beat。

#### Demux

[L127–L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L127-L146)：

```systemverilog
for (int j=0; j<NUM_HOST; j=j+1) begin
  if ((raw_axis_tuser[j] == (i+1)) && raw_axis_tvalid[j]) begin
    o_axis_tvalid[i] = raw_axis_tvalid[j];
    ...
```

- 感測器 `i` 收 `QP[8:1] == i + 1` 的封包：QP `0x002`/`0x003` → sensor 0，`0x004`/`0x005` → sensor 1，依此類推。
- `QP[8:1] == 0` 或超出 `NUM_SENSOR` 的封包沒有任何輸出，等於丟棄。
- 兩個 host 埠同一拍送給同一個感測器時，迴圈中 index 較大的 host 覆蓋較小的。**沒有仲裁**，資料會混在一起。

### 時序

![sensor_tx_pkt_proc 時序](../timing/sensor_tx_pkt_proc.svg)

64-bit、10 beat 輸入的示意。`H0`–`H5` 整拍丟掉，`H6|P` 是 header 與 payload 交界的 beat，`I` 是 ICRC。依 RTL 推導，未經模擬。

### 暫存器

無。

## 參考

<details markdown="1"><summary>參數（3）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `NUM_HOST` | `2` |  |
| `NUM_SENSOR` | `8` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_sensor_tx_pkt_proc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1663) | `AXI_DWIDTH = `HOST_WIDTH`、`NUM_HOST = `HOST_IF_INST`、`NUM_SENSOR = `SENSOR_TX_IF_INST` |

</details>

<details markdown="1"><summary>連線明細（5）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `stx_axis_drop` | `stx_axis_drop_tail` | drp_axis_* | `drp_axis_tdata`、`drp_axis_tkeep`、`drp_axis_tlast`、`drp_axis_tuser`、`drp_axis_tvalid` |
| `i_axis_*（輸入）` | `stx_axis_drop` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tvalid` |
| `其他（輸入）` | `stx_axis_drop` | i_dest_info | `i_dest_info` |
| `stx_axis_drop_tail` | `demux` | raw_axis_* | `raw_axis_tdata`、`raw_axis_tkeep`、`raw_axis_tlast`、`raw_axis_tuser`、`raw_axis_tvalid` |
| `demux` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |

</details>

<details markdown="1"><summary>埠（13）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `host_clk` | 輸入 | 1 |
| `host_rst` | 輸入 | 1 |
| `i_axis_tvalid` | 輸入 | `[NUM_HOST-1:0]` |
| `i_axis_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_tlast` | 輸入 | `[NUM_HOST-1:0]` |
| `i_axis_tuser` | 輸入 | `[NUM_HOST-1:0]` |
| `i_axis_tkeep` | 輸入 | `[KEEP_WIDTH-1:0]` |
| `i_dest_info` | 輸入 | `[71:0]` |
| `o_axis_tvalid` | 輸出 | `[NUM_SENSOR-1:0]` |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tlast` | 輸出 | `[NUM_SENSOR-1:0]` |
| `o_axis_tuser` | 輸出 | `[NUM_SENSOR-1:0]` |
| `o_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`u_sensor_tx_pkt_proc`）
