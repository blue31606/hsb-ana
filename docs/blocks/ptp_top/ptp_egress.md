# `ptp_egress`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_egress`**（`u_ptp_egress`）

## 功能綜觀

PTP 送出路徑，位於 `ptp_top` 內。把 `ptp_dly` 給的 PTP 訊息向量依訊息長度轉成 AXIS 封包輸出。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_egress.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv)（114 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![ptp_egress block view](ptp_egress.svg)](ptp_egress.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `req_to_axis` | [`vec_to_axis_dyn_len`](../lib/vec_to_axis_dyn_len.md) | 把 PTP 訊息向量轉成 AXIS 拍，長度依訊息類型（`o_ptp_tx_len`）而定。 |
| 本層邏輯「本層邏輯」 | — | PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0）… |

### `req_to_axis`（vec_to_axis_dyn_len）

把 PTP 訊息向量轉成 AXIS 拍，長度依訊息類型（`o_ptp_tx_len`）而定。

- 輸入來自：本模組的輸入埠（i_ptp_egress_data 等 3 條）
- 輸出送往：本模組的輸出埠（o_ptp_egress_busy）；埠 `o_axis_*`（o_axis_*）
- 參數：`DATA_WIDTH = PTP_EGRESS_WIDTH`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L56](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L56-L60)

### 本層邏輯「本層邏輯」

PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0），下游的 `tready` 回接給內部，`o_ptp_egress_busy` 取自封包產生器的 busy。實際組封包的邏輯在 `vec_to_axis` 子模組裡。

- 輸出送往：埠 `o_axis_*`（o_axis_*）
- 詳細說明：[本層邏輯](ptp_egress-logic.md)

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `ASSERT_ON` | `assert_output_axis`（axis_checker） | [L86–L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L86-L111) |

設定值：

- `ASSERT_ON`：各板級都未定義

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `SIMULATION`：[L94–L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L94-L96)

設定值：

- `SIMULATION`：各板級都未定義

## 參考

<details markdown="1"><summary>參數（6）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `NUM_HOST` | `2` |  |
| `W_NUM_HOST` | `NUM_HOST>1 ? $clog2(NUM_HOST) : 1` |  |
| `KEEP_WIDTH` | `AXI_DWIDTH/8` |  |
| `PTP_EGRESS_WIDTH` | `64*8` |  |
| `W_USER` | `17` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_top`](README.md) | [`u_ptp_egress`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L495) | `AXI_DWIDTH = AXI_DWIDTH`、`NUM_HOST = NUM_HOST`、`W_USER = W_USER`、`KEEP_WIDTH = KEEP_WIDTH`、`PTP_EGRESS_WIDTH = PTP_EGRESS_WIDTH` |

</details>

<details markdown="1"><summary>連線明細（4）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `req_to_axis` | `其他（輸出）` | o_ptp_egress_busy | `o_ptp_egress_busy` |
| `其他（輸入）` | `req_to_axis` | i_ptp_egress_data 等 3 條 | `i_ptp_egress_data`、`i_ptp_egress_len`、`i_ptp_egress_vld` |
| `req_to_axis` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `本層邏輯` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tuser` |

</details>

Assertion instance（不畫）：`assert_output_axis`（axis_checker）。

<details markdown="1"><summary>埠（14）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_ptp_egress_data` | 輸入 | `[PTP_EGRESS_WIDTH-1:0]` |
| `i_ptp_egress_vld` | 輸入 | 1 |
| `i_ptp_egress_len` | 輸入 | `[PTP_WIDTH-1:0]` |
| `o_ptp_egress_busy` | 輸出 | 1 |
| `i_hif_clk` | 輸入 | 1 |
| `i_hif_rst` | 輸入 | 1 |
| `o_axis_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[KEEP_WIDTH-1:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_axis_tlast` | 輸出 | 1 |
| `i_axis_tready` | 輸入 | 1 |

</details>

被誰使用：[`ptp_top`](README.md)（`u_ptp_egress`）
