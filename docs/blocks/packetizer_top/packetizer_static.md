# `packetizer_static`

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **`packetizer_static`**（`packetizer_static_inst`）

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer_static.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv)（255 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![packetizer_static block view](packetizer_static.svg)](packetizer_static.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](packetizer_static-logic.md) | 固定樣式（static pattern）的 packetizer。 |

## 說明

| 項目 | 說明 | 原始碼 |
|---|---|---|
| 可用 pattern | `PATTERN_MASK & FIXED_PATTERN_ALL_MASK` | [L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L57) |
| 歷史深度 | 所有啟用 pattern 中最大的 `NUM_CYCLES`（合成時計算） | [L66–L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L66-L86) |
| 排程 | `IDLE` 時依 `pack_scratch[5:0]` 查表取得 `ld_arr` / `max_addr` / `latency`，進入其他狀態後鎖住直到這筆交易結束；不支援的 ID 用「每列都讀」的排程（等同 bypass） | [L269–L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L269-L312)、[L108–L115](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L108-L115) |
| 路由 | 每個 pattern、每列、每個輸出 bit 都是合成時決定的接線；執行時只剩「依列號選列」與「依 ID 選 pattern」兩級多工器，再打一拍 | [L164–L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L164-L209) |
| VP | 只寫 VP 0；`duplicate` 時複製到所有 VP；VP 寬度 = `DIN_WIDTH` | [L213–L250](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L213-L250) |

列號與資料的相位：`pattern_cycle` 延遲 2 拍（`pattern_cycle_pipe[1]`），和可程式化路徑中 SORT RAM 讀取的相位一致（[L95–L97](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L95-L97)）。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DIN_WIDTH` | `64` |  |
| `VP_COUNT` | `1` |  |
| `DOUT_WIDTH` | `64` |  |
| `MTU` | `1500` |  |
| `PATTERN_MASK` | `{64{1'b1}}` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`packetizer_top`](README.md) | [`packetizer_static_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L489) | `DIN_WIDTH = DIN_WIDTH`、`VP_COUNT = VP_COUNT`、`DOUT_WIDTH = DOUT_WIDTH`、`PATTERN_MASK = PATTERN_MASK`、`MTU = MTU` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_vp` | [`virtual_port`](virtual_port.md) | for `gen_vp`（vp_idx < VP_COUNT） | [L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L225-L232) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | din 等 8 條 | `din`、`din_bypass`、`din_stall`、`din_valid`、`din_wait`、`duplicate`、`pattern_cycle`、`pattern_select` |
| `din_*（輸入）` | `本層邏輯` | din_* | `din_tlast` |
| `u_vp` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_vp` | `其他（輸出）` | vp_almost_full、vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `本層邏輯` | `u_vp` | din_tlast_pipe_*<br/>＋din_valid_pipe 等 3 條 | `din_tlast_pipe`、`din_valid_pipe`、`sort_dout`、`vp_ctrl` |
| `本層邏輯` | `其他（輸出）` | pattern_latency 等 4 條 | `pattern_latency`、`pattern_ld_arr`、`pattern_max_addr`、`pattern_supported` |

</details>

## 埠

<details><summary>25 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_sclk` | 輸入 | 1 |
| `i_srst` | 輸入 | 1 |
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `pattern_cycle` | 輸入 | `[3:0]` |
| `pattern_select` | 輸入 | `[5:0]` |
| `pattern_supported` | 輸出 | 1 |
| `pattern_ld_arr` | 輸出 | `[15:0]` |
| `pattern_max_addr` | 輸出 | `[3:0]` |
| `pattern_latency` | 輸出 | `[3:0]` |
| `vp_is_empty` | 輸出 | `[VP_COUNT-1:0]` |
| `vp_almost_full` | 輸出 | `[VP_COUNT-1:0]` |
| `din` | 輸入 | `[DIN_WIDTH-1:0]` |
| `din_valid` | 輸入 | 1 |
| `din_bypass` | 輸入 | 1 |
| `din_wait` | 輸入 | 1 |
| `din_stall` | 輸入 | 1 |
| `din_tlast` | 輸入 | 1 |
| `duplicate` | 輸入 | 1 |
| `o_axis_tvalid` | 輸出 | `[VP_COUNT-1:0]` |
| `o_axis_tlast` | 輸出 | `[VP_COUNT-1:0]` |
| `o_axis_tdata` | 輸出 | `[DOUT_WIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[DOUT_KWIDTH-1:0]` |
| `o_axis_tuser` | 輸出 | `[VP_COUNT-1:0]` |
| `i_axis_tready` | 輸入 | `[VP_COUNT-1:0]` |

</details>

## 被誰使用

- [`packetizer_top`](README.md)：`packetizer_static_inst`
