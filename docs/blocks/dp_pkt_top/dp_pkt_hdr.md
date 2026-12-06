# `dp_pkt_hdr`

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **`dp_pkt_hdr`**（`hdr_formation`）

## 功能綜觀

封包 header 的產生器，位於 `dp_pkt_top` 內。依 header 類型（RoCE、CoE 等）選擇 header 內容與長度，在 payload 之前以 AXIS 送出；送出期間 `o_busy` 為 1。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv)（253 行）。分類：資料路徑・緩衝。

## 方塊圖

[![dp_pkt_hdr block view](dp_pkt_hdr.svg)](dp_pkt_hdr.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_axis_reg` | [`axis_reg`](../lib/axis_reg.md) | header 輸出的暫存級。 |
| 本層邏輯「本層邏輯」 | — | 把封包 header 以 AXI-Stream 送出（header 在資料之前）。 |

### `u_axis_reg`（axis_reg）

header 輸出的暫存級。

- 輸入來自：本層邏輯「本層邏輯」（r_axis_*）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；本模組的輸出埠（o_busy）
- 參數：`DWIDTH = W_DATA + W_KEEP + W_USER + 1`、`SKID = 1'b1`
- 原始碼：[L236](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_hdr.sv#L236-L239)

### 本層邏輯「本層邏輯」

把封包 header 以 AXI-Stream 送出（header 在資料之前）。依 `i_header_type` 選擇 header 內容與長度：`000` RoCE header；`?01` CoE header；`010` metadata + 立即值（`i_wr_imm`）+ RoCE header；`?11` metadata + CoE header；`100` 立即值 + RoCE header（WRITE with IMM）。每種型式有固定的拍數（`HDR_xx_CYCLES`）與最後一拍 `tkeep`（`HDR_xx_TKEEP`）。`i_trigger` 上升沿啟動：AXI_SEND 每拍送 `hdr` 的第 `cnt` 段，下游 ready 才前進，`is_last` 依型式判斷倒數第二拍以便下一拍拉 `tlast`；AXI_LAST 送完回 IDLE。`tuser` 在觸發時取 `i_tuser`，整個 header 期間保持。

- 輸入來自：本模組的輸入埠（i_coe_header 等 6 條）；埠 `i_*`（i_*）
- 輸出送往：`u_axis_reg`（r_axis_*）
- 詳細說明：[本層邏輯](dp_pkt_hdr-logic.md)

## 參考

<details markdown="1"><summary>參數（8）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `W_DATA` | `64` |  |
| `W_KEEP` | `W_DATA/8` |  |
| `W_USER` | `17` |  |
| `ROCE_HDR_WIDTH` | `128` |  |
| `COE_HDR_WIDTH` | `128` |  |
| `WR_IMM_SIZE` | `128` |  |
| `METADATA_SIZE` | `128` |  |
| `PADDING_SIZE` | `128` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt_top`](README.md) | [`hdr_formation`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1411) | `W_DATA = W_DATA`、`W_KEEP = W_KEEP`、`W_USER = W_USER`、`ROCE_HDR_WIDTH = ROCE_HDR_WIDTH`、`COE_HDR_WIDTH = COE_HDR_WIDTH`、`WR_IMM_SIZE = 32`、`METADATA_SIZE = WR_IMM_SIZE`、`PADDING_SIZE = 128*8` |

</details>

<details markdown="1"><summary>連線明細（5）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | i_coe_header 等 6 條 | `i_coe_header`、`i_header_type`、`i_metadata`、`i_roce_header`、`i_trigger`、`i_wr_imm` |
| `i_*（輸入）` | `本層邏輯` | i_* | `i_tuser` |
| `u_axis_reg` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_axis_reg` | `其他（輸出）` | o_busy | `o_busy` |
| `本層邏輯` | `u_axis_reg` | r_axis_* | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |

</details>

<details markdown="1"><summary>埠（16）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_roce_header` | 輸入 | `[ROCE_HDR_WIDTH-1:0]` |
| `i_coe_header` | 輸入 | `[COE_HDR_WIDTH-1:0]` |
| `i_wr_imm` | 輸入 | `[WR_IMM_SIZE-1:0]` |
| `i_metadata` | 輸入 | `[METADATA_SIZE-1:0]` |
| `i_header_type` | 輸入 | `[2:0]` |
| `i_trigger` | 輸入 | 1 |
| `i_tuser` | 輸入 | `[W_USER-1:0]` |
| `o_busy` | 輸出 | 1 |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[W_DATA-1:0]` |
| `o_axis_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `i_axis_tready` | 輸入 | 1 |

</details>

被誰使用：[`dp_pkt_top`](README.md)（`hdr_formation`）
