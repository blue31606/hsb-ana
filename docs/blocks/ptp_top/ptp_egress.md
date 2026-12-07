# `ptp_egress`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_egress`**（`u_ptp_egress`）

## 功能綜觀

PTP 送出路徑，位於 `ptp_top` 內。把 `ptp_dly` 給的 PTP 訊息向量依訊息長度轉成 AXIS 封包輸出。

## 方塊圖

[![ptp_egress block view](ptp_egress.svg)](ptp_egress.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `req_to_axis` | [`vec_to_axis_dyn_len`](../lib/vec_to_axis_dyn_len.md) | 把 PTP 訊息向量轉成 AXIS 拍，長度依訊息類型（`o_ptp_tx_len`）而定。 |
| 本層邏輯：本層邏輯 | — | PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0）… |

### `req_to_axis`（vec_to_axis_dyn_len）

把 PTP 訊息向量轉成 AXIS 拍，長度依訊息類型（`o_ptp_tx_len`）而定。

### 本層邏輯：本層邏輯

PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0），下游的 `tready` 回接給內部，`o_ptp_egress_busy` 取自封包產生器的 busy。實際組封包的邏輯在 `vec_to_axis` 子模組裡。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `ASSERT_ON` | `assert_output_axis`（axis_checker） |

設定值：

- `ASSERT_ON`：各板級都未定義

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只改變本模組自己邏輯的條件：定義了 `SIMULATION`。

設定值：

- `SIMULATION`：各板級都未定義

## 相關

被誰使用：[`ptp_top`](README.md)（`u_ptp_egress`）
