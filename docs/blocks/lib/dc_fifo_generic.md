# `dc_fifo_generic`

位置：[`HOLOLINK_top`](../README.md) › [`streaming_cdc`](streaming_cdc.md) › [`dc_fifo_stub`](dc_fifo_stub.md) › **`dc_fifo_generic`**（`u_dc_fifo`）

## 功能綜觀

雙時脈 FIFO：讀寫指標以 Gray code 在兩個時脈之間同步，各自判斷 full / empty 與 almost 旗標；`RST_SYNC = "TRUE"` 時兩端 reset 先握手完成才開始運作。

## 方塊圖

[![dc_fifo_generic block view](dc_fifo_generic.svg)](dc_fifo_generic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_cdc_reset_handshake` | [`cdc_reset_handshake`](cdc_reset_handshake.md) | `RST_SYNC = "TRUE"` 時存在：讀寫兩端 reset 解除的握手，完成前 FIFO 不接受讀寫。 |
| `rd_ptr_sync_inst`、`wr_ptr_sync_inst`、`rd_ptr_sync_inst`、`wr_ptr_sync_inst` | [`data_sync`](data_sync.md) | Gray code 指標同步器：`wr_ptr_sync_inst` 把寫指標送到讀時脈（判斷空）… |
| 本層邏輯：本層邏輯 | — | 雙時脈 FIFO 的指標與旗標邏輯。 |

### `u_cdc_reset_handshake`（cdc_reset_handshake）

`RST_SYNC = "TRUE"` 時存在：讀寫兩端 reset 解除的握手，完成前 FIFO 不接受讀寫。

### `rd_ptr_sync_inst`、`wr_ptr_sync_inst`、`rd_ptr_sync_inst`、`wr_ptr_sync_inst`（data_sync）

Gray code 指標同步器：`wr_ptr_sync_inst` 把寫指標送到讀時脈（判斷空），`rd_ptr_sync_inst` 把讀指標送到寫時脈（判斷滿）；兩種 `RST_SYNC` 分支各有一組。

### 本層邏輯：本層邏輯

雙時脈 FIFO 的指標與旗標邏輯。寫入端：`wr_en = wr & ~full`（且 init_done）時寫 `lut_mem[wr_ptr]`，二進位指標 `wr_bin` 與 Gray 指標 `wr_gray` 同時前進；讀出端同理，`rd_en` 時讀出 `dout`，下一拍 `dval`。Gray 指標經 `wr_ptr_sync_inst` / `rd_ptr_sync_inst` 同步到對方時脈，再以 XOR 還原成二進位（`rd_bin_wrsync`、`wr_bin_rdsync`）算出各自看到的數量 `wrcount` / `rdcount`。`full` / `afull` / `empty` / `aempty` 都是暫存器輸出，用「下一拍的數量」加上本拍是否還在讀寫提前算好；對方的指標是經同步器延遲後的值。`over` / `under` 標出在滿 / 空時的寫入 / 讀取請求。reset 有同步與非同步兩種寫法。

## 運作機制

| 項目 | 行為 |
|---|---|
| 指標 | 二進位計數器 + Gray code（`(bin >> 1) ^ bin`），位址比深度多 1 bit 區分滿 / 空 |
| 跨時脈 | Gray 指標經 `data_sync` 2 級同步，再轉回二進位算數量；每次寫或讀只變 1 bit，所以多 bit 同步是安全的 |
| 實體深度 | `2^⌈log2(FIFO_DEPTH)⌉`：例如 VP FIFO 的 `FIFO_DEPTH = 1006` 實際是 1024 筆 |
| 旗標 | `full` / `afull` 在寫端、`empty` / `aempty` 在讀端計算；用同步後（較舊）的對方指標，所以偏保守 |
| 溢位 / 下溢 | `wr & full` 時不寫、`over` 拉高；`rd & empty` 時不讀、`under` 拉高。`dc_fifo_stub` 在 `ASSERT_ON` 時對兩者下 assertion |
| reset | 兩端都要 reset。`cdc_reset_handshake` 完成前，寫端不寫、讀端 `empty` 保持 1 |
| RAM | `MEM_STYLE`：LUT、BLOCK 或 AUTO。AUTO 時 `BUF_DEPTH < 128` 指定分散式、`FIFO_DEPTH ≥ 128` 指定 block，`FIFO_DEPTH` 在 65–127 之間時不加屬性 |

`dc_fifo_stub` 是包裝層，註解說明可替換為廠商原生 FIFO。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `RST_SYNC`

`"TRUE"` 時產生 `cdc_reset_handshake`：兩端 reset 互相握手完成後才 `wr_init_done / rd_init_done`；指標與旗標用同步 reset，指標同步器 `data_sync` 也用同步 reset。其他值時 init_done 固定為 1，暫存器用非同步 reset。

| 條件 | 產生的子區塊 |
|---|---|
| `RST_SYNC == "TRUE"` | `u_cdc_reset_handshake`（cdc_reset_handshake） |
| `RST_SYNC == "TRUE"` | `rd_ptr_sync_inst`（data_sync）、`wr_ptr_sync_inst`（data_sync） |
| 以上條件都不成立（`else`） | `rd_ptr_sync_inst`（data_sync）、`wr_ptr_sync_inst`（data_sync） |

只改變本模組自己邏輯的條件：以上條件都不成立（`else`）、`RST_SYNC == "TRUE"`。

設定值：

- `RST_SYNC` 預設 `"TRUE"`

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只改變本模組自己邏輯的條件：定義了 `SIMULATION`。

設定值：

- `SIMULATION`：各板級都未定義

### `BUF_DEPTH` / `FIFO_DEPTH` / `MEM_STYLE`

與 `sc_fifo` 相同：`MEM_STYLE` 為 `"LUT"` 或 `"AUTO"` 且深度小於 128 時用分散式 RAM，`"BLOCK"` 或 `"AUTO"` 且深度不小於 128 時用 block RAM。

只改變本模組自己邏輯的條件：`((BUF_DEPTH < 128) && (MEM_STYLE == "AUTO")) || MEM_STYLE == "LUT"`、`((FIFO_DEPTH >= 128) && (MEM_STYLE == "AUTO")) || MEM_STYLE == "BLOCK"`、以上條件都不成立（`else`）。

設定值：

- `FIFO_DEPTH` 預設 `512`
- `dc_fifo_stub` 的 `u_dc_fifo` 傳入 `FIFO_DEPTH`
- `MEM_STYLE` 預設 `"BLOCK"`
- `dc_fifo_stub` 的 `u_dc_fifo` 傳入 `MEM_STYLE`

## 相關

被誰使用：[`dc_fifo_stub`](dc_fifo_stub.md)（`u_dc_fifo`）
