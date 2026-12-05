# `virtual_port`

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **`virtual_port`**（`bypass_vp`）

一個 Virtual Port：依 `{select, commit}` 把 `din[select × VP_SIZE +: VP_SIZE]` 寫進 `axis_buffer`（雙時脈 FIFO，SIF → HIF），輸出端在 FIFO 還是 almost empty、又沒有 frame 結尾時先不放行，讓 `dp_pkt` 取資料時不會斷流。

原始碼：[`fpga/nv_hsb_ip/packetizer/virtual_port.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv)（258 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![virtual_port block view](virtual_port.svg)](virtual_port.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [選段與閘控](virtual_port-flow.md) | 從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO |

## 說明

`HOLOLINK_top` 使用 `DYNAMIC_VP = 0`：`ctrl = {select, commit}`，`commit && din_valid` 時把 `din[select × VP_SIZE +: VP_SIZE]` 寫進 FIFO（[L153–L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L153-L170)）。`DYNAMIC_VP = 1` 的可變長度累積邏輯（[L60–L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L60-L147)）在 `HOLOLINK_top` 不會被合成。

FIFO 大小（[L24–L30](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L24-L30)）：

| 參數 | 公式 | `MTU = 4096`、64-bit | `MTU = 1500`、64-bit | `MTU = 4096`、512-bit |
|---|---|---|---|---|
| `AE_FLAG` | `(MTU − 79) / (DOUT_WIDTH/8) + 1` | 503 | 178 | 63 |
| 深度 | `2 × AE_FLAG` | 1006（約 8 KB） | 356（約 2.8 KB） | 126（約 8 KB） |
| 實體深度（`dc_fifo` 補到 2 的次方） | | 1024 | 512 | 128 |
| `AF_FLAG` | `((深度 + 1) / 8) × 7` | 875 | 308 | 105 |

`AE_FLAG` 約等於一個封包的 payload（MTU 扣掉 79 byte header 預留），所以 FIFO 能放約 2 個封包的資料，almost-full 在 7/8。FIFO 設定 `NO_BACKPRESSURE = 1`，不會對寫入端背壓，防止溢位完全依賴上游看 `almost_full` 停止讀取（`pack_tready`）。排序網路管線約 `PACK_PIPE_COUNT + 3` 拍，遠小於 1/8 深度的餘裕。

輸出閘控（[L243–L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L243-L256)）：`tvalid` 只在「FIFO 不是 almost empty」「下游 ready」「FIFO 中已有完整 frame 結尾（`tlast_buffered`）」三者之一成立時放行。效果是 `dp_pkt_top` 在一個封包內不會斷流，除非 frame 已經結束。

`o_axis_tkeep` 固定全 1、`o_axis_tuser` 固定 0（[L254–L255](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L254-L255)）：frame 最後一個輸出 word 若未填滿，多出的 byte 仍標成有效，長度由 `dp_pkt_top` 依設定計算。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `VP_SIZE` | `64` |  |
| `DIN_WIDTH` | `64` |  |
| `DOUT_WIDTH` | `64` |  |
| `DSP_SHIFT` | `1` |  |
| `RESOLUTION` | `2` |  |
| `DYNAMIC_VP` | `0` |  |
| `CTRL_WIDTH` | `1` |  |
| `MTU` | `1500` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`packetizer`](packetizer.md) | [`vp_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L257) | `DIN_WIDTH = DIN_WIDTH`、`VP_SIZE = VP_SIZE_VEC[i[1:0]]`、`DOUT_WIDTH = DOUT_WIDTH`、`RESOLUTION = SORT_RESOLUTION`、`CTRL_WIDTH = CTRL_WIDTH_VP`、`DYNAMIC_VP = DYNAMIC_VP`、`MTU = MTU` |
| [`packetizer_static`](packetizer_static.md) | [`u_vp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L232) | `DIN_WIDTH = DIN_WIDTH`、`VP_SIZE = DIN_WIDTH`、`DOUT_WIDTH = DOUT_WIDTH`、`CTRL_WIDTH = CTRL_WIDTH_VP`、`DYNAMIC_VP = 0`、`MTU = MTU` |
| [`packetizer_top`](README.md) | [`bypass_vp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L566) | `DIN_WIDTH = DIN_WIDTH`、`VP_SIZE = DIN_WIDTH`、`DOUT_WIDTH = DOUT_WIDTH`、`CTRL_WIDTH = 1`、`DYNAMIC_VP = 0`、`MTU = MTU` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_in_is_last_sync` | [`pulse_sync`](../lib/pulse_sync.md) |  | [L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L198) |
| `axis_buffer` | [`axis_buffer`](../lib/axis_buffer.md) |  | [L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L210-L220) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_buffer` | `其他（輸出）` | almost_full、is_empty | `almost_full`、`is_empty` |
| `其他（輸入）` | `寫入選擇` | ctrl 等 3 條 | `ctrl`、`din`、`din_valid` |
| `din_*（輸入）` | `寫入選擇` | din_* | `din_tlast` |
| `axis_buffer` | `輸出閘控` | fifo_aempty、fifo_full | `fifo_aempty`、`fifo_full` |
| `u_in_is_last_sync` | `輸出閘控` | in_is_last_sync | `in_is_last_sync` |
| `axis_buffer` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tlast`、`o_axis_tvalid` |
| `寫入選擇` | `axis_buffer` | din_tlast_r_*、vp_wr_data_* 等 3 組 | `din_tlast_r`、`vp_wr_data`、`wr_en` |
| `寫入選擇` | `u_in_is_last_sync` | in_is_last | `in_is_last` |
| `輸出閘控` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tkeep`、`o_axis_tuser` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_sclk` | 輸入 | 1 |
| `i_srst` | 輸入 | 1 |
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `din` | 輸入 | `[DIN_WIDTH-1:0]` |
| `din_valid` | 輸入 | 1 |
| `din_tlast` | 輸入 | 1 |
| `ctrl` | 輸入 | `[CTRL_WIDTH-1:0]` |
| `is_empty` | 輸出 | 1 |
| `almost_full` | 輸出 | 1 |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[DOUT_WIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[DOUT_KWIDTH-1:0]` |
| `o_axis_tuser` | 輸出 | 1 |
| `i_axis_tready` | 輸入 | 1 |

## 被誰使用

- [`packetizer`](packetizer.md)：`vp_inst`
- [`packetizer_static`](packetizer_static.md)：`u_vp`
- [`packetizer_top`](README.md)：`bypass_vp`
