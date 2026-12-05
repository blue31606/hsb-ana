# `sensor_tx_pkt_proc`

位置：[`HOLOLINK_top`](../README.md) › **`sensor_tx_pkt_proc`**（`u_sensor_tx_pkt_proc`）

整個 HSB 一份。每個 host 埠去掉 54 byte header 與 4 byte ICRC，再依 BTH dest QP[8:1] 分給對應的 SIF TX。

原始碼：[`fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv)（149 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![sensor_tx_pkt_proc block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [demux](sensor_tx_pkt_proc-logic.md) | 依 BTH 的目的 QP 分流：`QP[8:1] == i + 1` 的封包送往第 i 個感測器 TX。 |

## 說明

把 `rx_parser` 送來的 RoCE STX 封包去掉 header 與 ICRC，依 BTH dest QP 送到對應的 SIF TX。整個 HSB 只有一個實例，處理所有 host 埠。

| 項目 | 值 |
|---|---|
| 原始碼 | [`sensor_tx/sensor_tx_pkt_proc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv)（148 行） |
| 實例 | [`HOLOLINK_top.sv#L1659`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1659) |
| 時脈 | `host_clk`（HIF） |
| 分析深度 | 逐行 |

### 參數

| 參數 | 傳入 | 說明 |
|---|---|---|
| `AXI_DWIDTH` | `HOST_WIDTH` | |
| `NUM_HOST` | `HOST_IF_INST` | 輸入數 |
| `NUM_SENSOR` | `SENSOR_TX_IF_INST` | 輸出數 |

內部常數：`HDR_BYTES = 14 + 20 + 8 + 12 = 54`（不含 VLAN，VLAN 在 `rx_parser` 已移除）；尾端去 32 bit（ICRC）。

### 介面

| 方向 | 名稱 | 寬度 | 說明 |
|---|---|---|---|
| in | `i_axis_*[NUM_HOST]` | `AXI_DWIDTH` | `rx_parser.o_stx_axis_*`，**沒有 `tready`** |
| in | `i_dest_info[NUM_HOST]` | 72 | `rx_parser.o_dest_info`，與資料同拍有效 |
| out | `o_axis_*[NUM_SENSOR]` | `AXI_DWIDTH` | → `tx_stream_buffer[i]`，**沒有 `tready`**，`tuser` 固定 0 |

### 內部結構

```mermaid
flowchart LR
  subgraph H0["每個 host 埠 k"]
    I(["i_axis_*[k]<br/>i_dest_info[k][56:49]"])
    D["axis_drop<br/>DROP_WIDTH = 432 bit"]
    T["axis_drop_tail<br/>DROP_WIDTH = 32 bit"]
    I -- "tuser ← dest_info[56:49]" --> D --> T
  end
  MX{{"Demux<br/>raw_axis_tuser[k] == i+1"}}
  T --> MX
  MX --> O0(["o_axis_*[0]"])
  MX --> O1(["o_axis_*[1]"])
  MX --> ON(["o_axis_*[N-1]"])
```

### 行為

#### 1. 帶著目的地走

`i_dest_info[k][56:49]`（= BTH dest QP 的 bit [8:1]）在去 header **之前**就放進 `tuser`（[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L87)），跟著每個 beat 穿過兩級去除邏輯。所以 demux 時看到的目的地一定屬於同一個封包。

#### 2. 去 header

[`axis_drop`](../lib/axis_drop.md#axis_drop)（[L77–L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L77-L96)），`DROP_WIDTH = 54 × 8 = 432`。以 64-bit 為例：

- `DROP_CYCLES = 7`、`VAL_BITS = 432 mod 64 = 48`。
- 前 6 個 beat 整個丟掉；第 7 個 beat 的前 6 byte 是 header，後 2 byte 是 payload。
- 之後每個輸出 beat = `{本拍 [47:0], 前一拍 [63:48]}`，也就是把 payload 往前對齊 6 byte。
- 最後可能多一個 `STATE_SEND_PAD` beat 送出剩下的 byte。
- 輸出是組合邏輯（同一拍），`o_axis_rx_tready = i_axis_tx_tready`（這裡綁 1）。

#### 3. 去 ICRC

[`axis_drop_tail`](../lib/axis_drop_tail.md#axis_drop_tail)（[L99–L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L99-L116)），去掉最後 4 byte。它是 `DROP_CYCLES = 2` 級的延遲線：看到 `tlast` 後回頭調整最後 1～2 個 beat 的 `tkeep` / `tlast`。如果最後一個 beat 只剩 ICRC，那個 beat 整個不送，`tlast` 提早到前一個 beat。

#### 4. Demux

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

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `NUM_HOST` | `2` |  |
| `NUM_SENSOR` | `8` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_sensor_tx_pkt_proc`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1663) | `AXI_DWIDTH = `HOST_WIDTH`、`NUM_HOST = `HOST_IF_INST`、`NUM_SENSOR = `SENSOR_TX_IF_INST` |

## 注意事項

1. Header 長度寫死 54 byte。RC WRITE 封包在 BTH 後還有 16 byte RETH，這裡不會去掉。`ENABLE_ROCE_ACK` 時 `rx_parser` 會接受 RC WRITE，RETH 會留在送給感測器的資料裡（R + X：host 軟體送往 HSB 的只有 UC SEND，板級也都沒有定義 `SIF_TX_ROCE_RC_ENABLE`，所以只有第三方 RC requester 會觸發）。（[TX-6](../system/issues.md)）
2. 感測器選擇的位元範圍和 `roce_ack` 不同，見 [roce_ack 注意事項 1](../rx_parser/roce_ack.md#注意事項)。（[TX-5](../system/issues.md)）
3. 整條路徑沒有 `tready`。下游只能靠 `tx_stream_buffer` 的 FIFO 吸收，滿了就遺失資料。（[TX-7](../system/issues.md)）
4. 輸出只保留 Ethernet 封包邊界（`tlast`）。frame、line 等資訊必須在 payload 裡。

### TX-6

**低（啟用時）**｜header 長度寫死 54 byte，RC WRITE 的 16 byte RETH 留在送給感測器的資料裡

- 觸發條件：`ENABLE_ROCE_ACK` 且 requester 用 RC WRITE。host 軟體送往 HSB 的只有 UC SEND（`cpu_roce_frame_transmitter`、`roce_transmitter_op`），所以只有第三方 requester 會觸發
- 確認方法：R + X
- 建議修正：依 opcode 決定要去掉的長度（WRITE_FIRST / ONLY 多 16 byte）
- 定向測試 S8 `dt_rc_write_reth`（系統（`SIF_TX_ROCE_RC_ENABLE`））：激勵：RC RDMA WRITE ONLY（`0x0A`），RETH 填 `E0`–`E7`、`DEADBEEF`、長度，資料 1024 byte `00 01 02 …`；判斷：感測器收到剛好 1024 byte，開頭是 `00 01`；在 `41cecaa` 上預期：多出 16 byte RETH，開頭是 `E0`，失敗

### TX-7

**中**｜路徑沒有 `tready`（`axis_buffer_tx` 的 `gbx_axis_tready` 寫死 1），FIFO 滿時遺失 beat；`tlast` 遺失時兩個封包接成一個。不會造成之後的封包永久錯位

- 觸發條件：host 送得比感測器消耗快且 PAUSE 未啟用；或 `tx_data_output_ena = 0` 期間就有資料送入
- 確認方法：R
- 建議修正：FIFO 滿時丟整包並補 `tlast`；或在 SOF 檢查空間；啟用前的資料直接丟棄
- 定向測試 S9 `dt_stx_overflow_boundary`（系統（`SENSOR_TX_IF_INST`））：激勵：關掉 PAUSE、感測器 `tready = 0`，送約 1.5 倍緩衝量的 1000-byte 封包（每包填自己的編號），放開後再送 2 包；判斷：每個輸出封包都剛好是一個輸入封包（1000 byte、內容一致）；溢位本身允許；在 `41cecaa` 上預期：有被截斷或合併的封包，失敗

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `stx_axis_drop` | [`axis_drop`](../lib/axis_drop.md) | for `gen_stx_pre_proc`（k<NUM_HOST） | [L77](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L77-L81) |
| `stx_axis_drop_tail` | [`axis_drop_tail`](../lib/axis_drop_tail.md) | for `gen_stx_pre_proc`（k<NUM_HOST） | [L99](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L99-L103) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `stx_axis_drop` | `stx_axis_drop_tail` | drp_axis_* | `drp_axis_tdata`、`drp_axis_tkeep`、`drp_axis_tlast`、`drp_axis_tuser`、`drp_axis_tvalid` |
| `i_axis_*（輸入）` | `stx_axis_drop` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tvalid` |
| `其他（輸入）` | `stx_axis_drop` | i_dest_info | `i_dest_info` |
| `stx_axis_drop_tail` | `demux` | raw_axis_* | `raw_axis_tdata`、`raw_axis_tkeep`、`raw_axis_tlast`、`raw_axis_tuser`、`raw_axis_tvalid` |
| `demux` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |

</details>

## 埠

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

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_sensor_tx_pkt_proc`
