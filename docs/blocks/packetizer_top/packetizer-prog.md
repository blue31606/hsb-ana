# `packetizer`：排程與設定 RAM

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › [`packetizer`](packetizer.md) › **排程與設定 RAM**

排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 `PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 [packetizer_raw10](../timing/packetizer_raw10.svg)。

[![排程與設定 RAM](packetizer-prog.svg)](packetizer-prog.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 輸入歷史 din_pipe

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `din`、`din_stall`、`din_valid`、`din_wait` |
| ← | `din_*（輸入埠）` | `din_tlast`、`din_tuser` |
| → | `vp_inst` | `din_tlast_pipe`、`din_valid_pipe` |
| → | `sort_inst` | `sort_din`、`tuser_pipe` |

### 原始碼

送出的訊號在這些行被指定：[`din_valid_pipe` L150](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L150)、[`din_tlast_pipe` L151](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L151)、[`tuser_pipe` L152](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L152)、[`din_valid_pipe` L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L161)、[`tuser_pipe` L162](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L162)、[`din_tlast_pipe` L163](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L163)、[`din_valid_pipe` L167](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L167)、[`tuser_pipe` L168](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L168)、[`din_tlast_pipe` L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L169)、[`sort_din` L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L178)。

## 設定 RAM

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `ram_addr`、`ram_wr`、`ram_wr_data` |
| → | `sort_inst` | `sort_sel` |

### 原始碼

送出的訊號在這些行被指定：[`sort_sel` L211](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L211)。

## 排程 FSM（`packetizer_top`）

這段邏輯在上層 [`packetizer_top`](README.md)。
