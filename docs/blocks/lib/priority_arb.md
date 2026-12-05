# `priority_arb`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › **`priority_arb`**（`axis_arb`）

原始碼：[`fpga/nv_hsb_ip/misc/priority_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv)（93 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![priority_arb block view](priority_arb.svg)](priority_arb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [grant 規則](priority_arb-grant.md) | 與 `rrarb` 同樣的 lock 規則，挑新的時取 index 最小的 req。 |
| [本層邏輯](priority_arb-logic.md) | 固定優先權仲裁加上鎖定：`out` 是 `req` 的 find-first（最低位優先）。 |

## 運作

固定優先權仲裁加上鎖定：`out` 是 `req` 的 find-first（最低位優先）。上一拍的授權 `gnt_d1` 若仍在請求，或 `STICKY_EN` 時匯流排不是 idle，就鎖住沿用 `gnt_d1`；不鎖且非 idle 時輸出 0（等目前封包結束）；idle 時才給新的最高優先請求。換句話說：封包進行中不換人，封包之間才重新比優先權。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `WIDTH` | `1` |  |
| `STICKY_EN` | `0` |  |
| `PORT_EN` | `{WIDTH{1'b1}}` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md) | [`u_priority_arb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L167) | `WIDTH = W_EVENT` |
| [`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md) | [`u_priority_arb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L121) | `WIDTH = N_INPT` |
| [`axis_arb`](axis_arb.md) | [`axis_arb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L132) | `WIDTH = N_INPT`、`STICKY_EN = STICKY_EN` |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `idle` | 輸入 | 1 |
| `req` | 輸入 | `[WIDTH-1:0]` |
| `gnt` | 輸出 | `[WIDTH-1:0]` |

## 被誰使用

- [`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)：`u_priority_arb`
- [`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md)：`u_priority_arb`
- [`axis_arb`](axis_arb.md)：`axis_arb`
