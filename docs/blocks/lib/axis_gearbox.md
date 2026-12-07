# `axis_gearbox`

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › **`axis_gearbox`**（`u_axis_in_gearbox`）

## 功能綜觀

**AXIS 寬度轉換：輸入寬度小於輸出時累積多拍成一拍，大於時把一拍拆成多拍，相等時直接連線。**

## 方塊圖

[![axis_gearbox block view](axis_gearbox.svg)](axis_gearbox.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

AXI-Stream 寬度轉換。

| 情況 | 做法 |
|---|---|
| 輸入 = 輸出寬度 | 直接接線 |
| 放寬且為整數倍（例如 64 → 512） | 依序把 `DOUT/DIN` 拍輸入填進一拍輸出（`cnt_r` 指位置），填滿或遇到 `tlast` 就送出；未填的 byte `tkeep` 為 0 |
| 縮窄且為整數倍（例如 512 → 64） | 一拍輸入拆成多拍輸出，依 `tkeep` 送到最後一個有效 byte 為止 |
| 非整數倍 | 用 `DIN + DOUT` 寬的暫存區累積 byte，夠一拍輸出就送；`tlast` 時把剩餘的一次清出（flush） |

**`tuser`：整數倍時直接帶過；`USER_LAST_BEAT_MASK` 標出只在封包最後一拍有效的 `tuser` 位元。** 用在 `axis_buffer` 與 `axis_buffer_tx` 的兩端（進 FIFO 前放寬、出 FIFO 後縮回）。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>2 組條件：DIN_WIDTH / DOUT_WIDTH、EVEN_MULTIPLE</summary>

### `DIN_WIDTH` / `DOUT_WIDTH`

| 條件 | RTL 行為 |
|---|---|
| `DOUT_WIDTH == DIN_WIDTH` | 直接連線。 |
| `DOUT_WIDTH > DIN_WIDTH` | 放大：累積多拍輸入組成一拍輸出。 |
| `DOUT_WIDTH < DIN_WIDTH` | 縮小：一拍輸入拆成多拍輸出。 |

**只改變本模組自己邏輯的條件**：`DOUT_WIDTH == DIN_WIDTH`、`DOUT_WIDTH > DIN_WIDTH`、以上條件都不成立（`else`）。

設定值：

- `DIN_WIDTH` 預設 `8`
- `axis_buffer` 的 `u_axis_in_gearbox` 傳入 `IN_DWIDTH`
- `axis_buffer` 的 `u_axis_out_gearbox` 傳入 `CENTER_WIDTH`
- `axis_buffer_tx` 的 `u_axis_in_gearbox` 傳入 `IN_DWIDTH`
- `axis_buffer_tx` 的 `u_axis_out_gearbox` 傳入 `CENTER_WIDTH`
- `DOUT_WIDTH` 預設 `32`
- `axis_buffer` 的 `u_axis_in_gearbox` 傳入 `CENTER_WIDTH`
- `axis_buffer` 的 `u_axis_out_gearbox` 傳入 `OUT_DWIDTH`
- `axis_buffer_tx` 的 `u_axis_in_gearbox` 傳入 `CENTER_WIDTH`
- `axis_buffer_tx` 的 `u_axis_out_gearbox` 傳入 `OUT_DWIDTH`

### `EVEN_MULTIPLE`

寬度為整數倍時（`EVEN_MULTIPLE`），以比例 `MW_RATIO` 與計數器 `cnt` 直接定位每拍的位置；非整數倍時改用位元累積緩衝處理餘數。

**只改變本模組自己邏輯的條件**：`EVEN_MULTIPLE`、以上條件都不成立（`else`）。

</details>

## 相關

被誰使用：[`axis_buffer`](axis_buffer.md)（`u_axis_in_gearbox`、`u_axis_out_gearbox`）；[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`u_axis_in_gearbox`、`u_axis_out_gearbox`）
