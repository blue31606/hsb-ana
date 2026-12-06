# `virtual_port`

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **`virtual_port`**（`bypass_vp`）

## 功能綜觀

Virtual Port（VP）：把資料路徑的輸出累積成 `VP_SIZE` 單位寫入雙時脈 FIFO，從感測器時脈跨到 host 時脈輸出。

寫入方式由 `DYNAMIC_VP` 決定（固定大小或可變長度累積）。輸出端在 FIFO 內有完整 frame 結尾或資料足夠時才放行，並回報 almost-full / empty 給上游做背壓。

原始碼：[`fpga/nv_hsb_ip/packetizer/virtual_port.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv)（258 行）。分類：封包資料路徑。

## 方塊圖

[![virtual_port block view](virtual_port.svg)](virtual_port.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_in_is_last_sync` | [`pulse_sync`](../lib/pulse_sync.md) | 寫入端寫入 frame 最後一筆時產生脈衝，同步到輸出時脈，讓輸出閘控知道 FIFO 內已有完整 frame 結尾。 |
| `axis_buffer` | [`axis_buffer`](../lib/axis_buffer.md) | VP 的雙時脈 FIFO：SIF 時脈寫入、HIF 時脈讀出，並把 `VP_SIZE` 寬度轉成輸出寬度。 |
| 本層邏輯「寫入選擇」 | — | 從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO |
| 本層邏輯「輸出閘控」 | — | 從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO |

### `u_in_is_last_sync`（pulse_sync）

寫入端寫入 frame 最後一筆時產生脈衝，同步到輸出時脈，讓輸出閘控知道 FIFO 內已有完整 frame 結尾。

- 輸入來自：本層邏輯「寫入選擇」（in_is_last）
- 輸出送往：本層邏輯「輸出閘控」（in_is_last_sync）
- 原始碼：[L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L198)

### `axis_buffer`（axis_buffer）

VP 的雙時脈 FIFO：SIF 時脈寫入、HIF 時脈讀出，並把 `VP_SIZE` 寬度轉成輸出寬度。

- 輸入來自：本層邏輯「寫入選擇」（din_tlast_r_*、vp_wr_data_* 等 3 組）
- 輸出送往：本模組的輸出埠（almost_full、is_empty）；本層邏輯「輸出閘控」（fifo_aempty、fifo_full）；埠 `o_axis_*`（o_axis_*）
- 參數：`IN_DWIDTH = VP_SIZE`、`OUT_DWIDTH = DOUT_WIDTH`、`BUF_DEPTH = WR_VP_DEPTH`、`WAIT2SEND = 0`、`DUAL_CLOCK = 1`、`ALMOST_FULL_DEPTH = AF_FLAG`、`ALMOST_EMPTY_DEPTH = AE_FLAG`、`OUTPUT_SKID = 1`、`NO_BACKPRESSURE = 1`
- 原始碼：[L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L210-L220)

### 本層邏輯「寫入選擇」

從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO；輸出 `tvalid` 要等 FIFO 夠一包、下游正在取，或已有 frame 結尾時才放行，所以 `dp_pkt_top` 取一包時不會斷流。

- 輸入來自：本模組的輸入埠（ctrl 等 3 條）；埠 `din_*`（din_*）
- 輸出送往：`axis_buffer`（din_tlast_r_*、vp_wr_data_* 等 3 組）；`u_in_is_last_sync`（in_is_last）
- 詳細說明：[寫入選擇](virtual_port-flow.md)

### 本層邏輯「輸出閘控」

從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO；輸出 `tvalid` 要等 FIFO 夠一包、下游正在取，或已有 frame 結尾時才放行，所以 `dp_pkt_top` 取一包時不會斷流。

- 輸入來自：`axis_buffer`（fifo_aempty、fifo_full）；`u_in_is_last_sync`（in_is_last_sync）
- 輸出送往：埠 `o_axis_*`（o_axis_*）
- 詳細說明：[輸出閘控](virtual_port-flow.md)

## 運作細節

機制專頁：

- [選段與閘控](virtual_port-flow.md)：從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO

FIFO 大小（[L24–L30](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L24-L30)）：

| 參數 | 公式 | `MTU = 4096`、64-bit | `MTU = 1500`、64-bit | `MTU = 4096`、512-bit |
|---|---|---|---|---|
| `AE_FLAG` | `(MTU − 79) / (DOUT_WIDTH/8) + 1` | 503 | 178 | 63 |
| 深度 | `2 × AE_FLAG` | 1006（約 8 KB） | 356（約 2.8 KB） | 126（約 8 KB） |
| 實體深度（`dc_fifo` 補到 2 的次方） | | 1024 | 512 | 128 |
| `AF_FLAG` | `((深度 + 1) / 8) × 7` | 875 | 308 | 105 |

`AE_FLAG` 約等於一個封包的 payload（MTU 扣掉 79 byte header 預留），所以 FIFO 能放約 2 個封包的資料，almost-full 在 7/8。FIFO 設定 `NO_BACKPRESSURE = 1`，不對寫入端背壓；上游看 `almost_full`（`pack_tready`）停止讀取。排序網路管線約 `PACK_PIPE_COUNT + 3` 拍。

輸出閘控（[L243–L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L243-L256)）：`tvalid` 只在「FIFO 不是 almost empty」「下游 ready」「FIFO 中已有完整 frame 結尾（`tlast_buffered`）」三者之一成立時放行。效果是 `dp_pkt_top` 在一個封包內不會斷流，除非 frame 已經結束。

`o_axis_tkeep` 固定全 1、`o_axis_tuser` 固定 0（[L254–L255](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L254-L255)）：frame 最後一個輸出 word 若未填滿，多出的 byte 仍標成有效，長度由 `dp_pkt_top` 依設定計算。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `DYNAMIC_VP`

| 值 | RTL 行為 |
|---|---|
| `1`（Dynamic VP） | `ctrl = {len, start}`：每拍從 `din` 的 `start × RESOLUTION` 位置取 `len × RESOLUTION` 位元，左移接到累積中的資料後面（`cnt` 記錄已累積位元數）；累積滿 `VP_SIZE` 才寫一筆到 FIFO，超出的部分留在 `vp_buffer` 給下一筆。 |
| `0`（Static VP） | `ctrl = {select, commit}`：`commit` 為 1 時把 `din[select × VP_SIZE +: VP_SIZE]` 整段寫入 FIFO；每筆寫入大小固定為 `VP_SIZE`。 |

兩種模式後面的 `axis_buffer`（雙時脈、`NO_BACKPRESSURE = 1`）與 tlast 計數相同。`HOLOLINK_top` 傳入 `PACK_DYN_VP = 0`；`packetizer_top` 的 bypass 路徑也固定 `DYNAMIC_VP = 0`。

只有宣告、assign 或 always 的分支：

- `DYNAMIC_VP==1`：[L60–L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L60-L147)
- 以上條件都不成立（`else`）：[L148–L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L148-L172)

設定值：

- `DYNAMIC_VP` 預設 `0`
- `packetizer` 的 `vp_inst` 傳入 `DYNAMIC_VP`
- `packetizer_static` 的 `u_vp` 傳入 `0`
- `packetizer_top` 的 `bypass_vp` 傳入 `0`

### `DSP_SHIFT`

只在 `DYNAMIC_VP = 1` 時有作用，決定左移器的實作：

| 值 | RTL 行為 |
|---|---|
| `1` | 低 4 位移量用乘法 `din × 2^shift[3:0]`（對應到 DSP），高位移量用 16 位元一步的移位。 |
| `0` | 先用 `select` 取出 `din` 中 `2 × VP_SIZE` 寬的一段，再用一般移位器移 `shift[$clog2(VP_SIZE):0]`。 |

只有宣告、assign 或 always 的分支：

- `DSP_SHIFT == 1`：[L82–L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L82-L90)
- 以上條件都不成立（`else`）：[L91–L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L91-L96)

設定值：

- `DSP_SHIFT` 預設 `1`

## 參考

<details markdown="1"><summary>參數（8）</summary>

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

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`packetizer`](packetizer.md) | [`vp_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L257) | `DIN_WIDTH = DIN_WIDTH`、`VP_SIZE = VP_SIZE_VEC[i[1:0]]`、`DOUT_WIDTH = DOUT_WIDTH`、`RESOLUTION = SORT_RESOLUTION`、`CTRL_WIDTH = CTRL_WIDTH_VP`、`DYNAMIC_VP = DYNAMIC_VP`、`MTU = MTU` |
| [`packetizer_static`](packetizer_static.md) | [`u_vp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L232) | `DIN_WIDTH = DIN_WIDTH`、`VP_SIZE = DIN_WIDTH`、`DOUT_WIDTH = DOUT_WIDTH`、`CTRL_WIDTH = CTRL_WIDTH_VP`、`DYNAMIC_VP = 0`、`MTU = MTU` |
| [`packetizer_top`](README.md) | [`bypass_vp`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L566) | `DIN_WIDTH = DIN_WIDTH`、`VP_SIZE = DIN_WIDTH`、`DOUT_WIDTH = DOUT_WIDTH`、`CTRL_WIDTH = 1`、`DYNAMIC_VP = 0`、`MTU = MTU` |

</details>

<details markdown="1"><summary>連線明細（9）</summary>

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

<details markdown="1"><summary>埠（16）</summary>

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

</details>

被誰使用：[`packetizer`](packetizer.md)（`vp_inst`）；[`packetizer_static`](packetizer_static.md)（`u_vp`）；[`packetizer_top`](README.md)（`bypass_vp`）
