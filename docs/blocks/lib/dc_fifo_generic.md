# `dc_fifo_generic`

位置：[`HOLOLINK_top`](../README.md) › [`streaming_cdc`](streaming_cdc.md) › [`dc_fifo_stub`](dc_fifo_stub.md) › **`dc_fifo_generic`**（`u_dc_fifo`）

## 功能綜觀

雙時脈 FIFO：讀寫指標以 Gray code 在兩個時脈之間同步，各自判斷 full / empty 與 almost 旗標；`RST_SYNC = "TRUE"` 時兩端 reset 先握手完成才開始運作。

原始碼：[`fpga/nv_hsb_ip/misc/dc_fifo_generic.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv)（399 行）。分類：資料路徑・緩衝。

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
| 本層邏輯「本層邏輯」 | — | 雙時脈 FIFO 的指標與旗標邏輯。 |

### `u_cdc_reset_handshake`（cdc_reset_handshake）

`RST_SYNC = "TRUE"` 時存在：讀寫兩端 reset 解除的握手，完成前 FIFO 不接受讀寫。

- 輸出送往：本層邏輯「本層邏輯」（rd_init_done、wr_init_done）
- 所在區塊：if（RST_SYNC == "TRUE"）
- 原始碼：[L74](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L74)

### `rd_ptr_sync_inst`、`wr_ptr_sync_inst`、`rd_ptr_sync_inst`、`wr_ptr_sync_inst`（data_sync）

Gray code 指標同步器：`wr_ptr_sync_inst` 把寫指標送到讀時脈（判斷空），`rd_ptr_sync_inst` 把讀指標送到寫時脈（判斷滿）；兩種 `RST_SYNC` 分支各有一組。

- 輸入來自：本層邏輯「本層邏輯」（rd_gray）；本層邏輯「本層邏輯」（rd_gray）；本層邏輯「本層邏輯」（wr_gray）；本層邏輯「本層邏輯」（wr_gray）
- 輸出送往：本層邏輯「本層邏輯」（rd_gray_wrsync）；本層邏輯「本層邏輯」（rd_gray_wrsync）；本層邏輯「本層邏輯」（wr_gray_rdsync）；本層邏輯「本層邏輯」（wr_gray_rdsync）
- 參數：`DATA_WIDTH = ADDR_WIDTH`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：if（RST_SYNC == "TRUE"）
- 原始碼：[L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L209-L213)

### 本層邏輯「本層邏輯」

雙時脈 FIFO 的指標與旗標邏輯。寫入端：`wr_en = wr & ~full`（且 init_done）時寫 `lut_mem[wr_ptr]`，二進位指標 `wr_bin` 與 Gray 指標 `wr_gray` 同時前進；讀出端同理，`rd_en` 時讀出 `dout`，下一拍 `dval`。Gray 指標經 `wr_ptr_sync_inst` / `rd_ptr_sync_inst` 同步到對方時脈，再以 XOR 還原成二進位（`rd_bin_wrsync`、`wr_bin_rdsync`）算出各自看到的數量 `wrcount` / `rdcount`。`full` / `afull` / `empty` / `aempty` 都是暫存器輸出，用「下一拍的數量」加上本拍是否還在讀寫提前算好；對方的指標是經同步器延遲後的值。`over` / `under` 標出在滿 / 空時的寫入 / 讀取請求。reset 有同步與非同步兩種寫法。

- 輸入來自：本模組的輸入埠（din）；`rd_ptr_sync_inst`（rd_gray_wrsync）；`rd_ptr_sync_inst`（rd_gray_wrsync）；`u_cdc_reset_handshake`（rd_init_done、wr_init_done）；`wr_ptr_sync_inst`（wr_gray_rdsync）；`wr_ptr_sync_inst`（wr_gray_rdsync）
- 輸出送往：本模組的輸出埠（aempty 等 8 條）；`rd_ptr_sync_inst`（rd_gray）；`rd_ptr_sync_inst`（rd_gray）；`wr_ptr_sync_inst`（wr_gray）；`wr_ptr_sync_inst`（wr_gray）
- 詳細說明：[本層邏輯](dc_fifo_generic-logic.md)

## 運作細節

| 項目 | 行為 |
|---|---|
| 指標 | 二進位計數器 + Gray code（`(bin >> 1) ^ bin`），位址比深度多 1 bit 區分滿 / 空 |
| 跨時脈 | Gray 指標經 `data_sync` 2 級同步，再轉回二進位算數量；每次寫或讀只變 1 bit，所以多 bit 同步是安全的 |
| 實體深度 | `2^⌈log2(FIFO_DEPTH)⌉`：例如 VP FIFO 的 `FIFO_DEPTH = 1006` 實際是 1024 筆 |
| 旗標 | `full` / `afull` 在寫端、`empty` / `aempty` 在讀端計算；用同步後（較舊）的對方指標，所以偏保守 |
| 溢位 / 下溢 | `wr & full` 時不寫、`over` 拉高；`rd & empty` 時不讀、`under` 拉高。`dc_fifo_stub` 在 `ASSERT_ON` 時對兩者下 assertion |
| reset | 兩端都要 reset。`cdc_reset_handshake` 完成前，寫端不寫、讀端 `empty` 保持 1 |
| RAM | `MEM_STYLE`：LUT、BLOCK 或 AUTO。AUTO 時 `BUF_DEPTH < 128` 指定分散式、`FIFO_DEPTH ≥ 128` 指定 block，`FIFO_DEPTH` 在 65–127 之間時不加屬性（[dc_fifo_generic.sv#L357–L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L357-L370)） |

`dc_fifo_stub` 是包裝層，註解說明可替換為廠商原生 FIFO。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `RST_SYNC`

`"TRUE"` 時產生 `cdc_reset_handshake`：兩端 reset 互相握手完成後才 `wr_init_done / rd_init_done`；指標與旗標用同步 reset，指標同步器 `data_sync` 也用同步 reset。其他值時 init_done 固定為 1，暫存器用非同步 reset。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `RST_SYNC == "TRUE"` | `u_cdc_reset_handshake`（cdc_reset_handshake） | [L73–L82](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L73-L82) |
| `RST_SYNC == "TRUE"` | `rd_ptr_sync_inst`（data_sync）、`wr_ptr_sync_inst`（data_sync） | [L208–L230](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L208-L230) |
| 以上條件都不成立（`else`） | `rd_ptr_sync_inst`（data_sync）、`wr_ptr_sync_inst`（data_sync） | [L231–L253](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L231-L253) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L83–L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L83-L86)、[L122–L135](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L122-L135)、[L173–L188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L173-L188)、[L286–L299](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L286-L299)、[L325–L338](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L325-L338)
- `RST_SYNC == "TRUE"`：[L108–L121](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L108-L121)、[L157–L172](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L157-L172)、[L272–L285](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L272-L285)、[L311–L324](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L311-L324)

設定值：

- `RST_SYNC` 預設 `"TRUE"`

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `SIMULATION`：[L98–L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L98-L103)

設定值：

- `SIMULATION`：各板級都未定義

### `BUF_DEPTH` / `FIFO_DEPTH` / `MEM_STYLE`

與 `sc_fifo` 相同：`MEM_STYLE` 為 `"LUT"` 或 `"AUTO"` 且深度小於 128 時用分散式 RAM，`"BLOCK"` 或 `"AUTO"` 且深度不小於 128 時用 block RAM。

只有宣告、assign 或 always 的分支：

- `((BUF_DEPTH < 128) && (MEM_STYLE == "AUTO")) || MEM_STYLE == "LUT"`：[L357–L369](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L357-L369)
- `((FIFO_DEPTH >= 128) && (MEM_STYLE == "AUTO")) || MEM_STYLE == "BLOCK"`：[L370–L382](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L370-L382)
- 以上條件都不成立（`else`）：[L383–L394](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L383-L394)

設定值：

- `FIFO_DEPTH` 預設 `512`
- `dc_fifo_stub` 的 `u_dc_fifo` 傳入 `FIFO_DEPTH`
- `MEM_STYLE` 預設 `"BLOCK"`
- `dc_fifo_stub` 的 `u_dc_fifo` 傳入 `MEM_STYLE`

## 參考

<details markdown="1"><summary>參數（7）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `16` |  |
| `FIFO_DEPTH` | `512` |  |
| `ALMOST_FULL` | `FIFO_DEPTH-4` |  |
| `ALMOST_EMPTY` | `4` |  |
| `SYNC_DEPTH` | `2` |  |
| `RST_SYNC` | `"TRUE"` | "TRUE"\|"FALSE" |
| `MEM_STYLE` | `"BLOCK"` | "LUT"\|"BLOCK" |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dc_fifo_stub`](dc_fifo_stub.md) | [`u_dc_fifo`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv#L58) | `DATA_WIDTH = DATA_WIDTH`、`FIFO_DEPTH = FIFO_DEPTH`、`ALMOST_FULL = ALMOST_FULL`、`ALMOST_EMPTY = ALMOST_EMPTY`、`MEM_STYLE = MEM_STYLE` |

</details>

<details markdown="1"><summary>連線明細（12）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | din | `din` |
| `其他（輸入）` | `其他（輸出）` | over、under | `over`、`under` |
| `rd_ptr_sync_inst` | `本層邏輯` | rd_gray_wrsync | `rd_gray_wrsync` |
| `rd_ptr_sync_inst` | `本層邏輯` | rd_gray_wrsync | `rd_gray_wrsync` |
| `u_cdc_reset_handshake` | `本層邏輯` | rd_init_done、wr_init_done | `rd_init_done`、`wr_init_done` |
| `wr_ptr_sync_inst` | `本層邏輯` | wr_gray_rdsync | `wr_gray_rdsync` |
| `wr_ptr_sync_inst` | `本層邏輯` | wr_gray_rdsync | `wr_gray_rdsync` |
| `本層邏輯` | `其他（輸出）` | aempty 等 8 條 | `aempty`、`afull`、`dout`、`dval`、`empty`、`full`、`rdcount`、`wrcount` |
| `本層邏輯` | `rd_ptr_sync_inst` | rd_gray | `rd_gray` |
| `本層邏輯` | `rd_ptr_sync_inst` | rd_gray | `rd_gray` |
| `本層邏輯` | `wr_ptr_sync_inst` | wr_gray | `wr_gray` |
| `本層邏輯` | `wr_ptr_sync_inst` | wr_gray | `wr_gray` |

</details>

<details markdown="1"><summary>埠（18）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `rst` | 輸入 | 1 |
| `wrclk` | 輸入 | 1 |
| `wrrst` | 輸入 | 1 |
| `wr` | 輸入 | 1 |
| `din` | 輸入 | `[DATA_WIDTH-1:0]` |
| `wrcount` | 輸出 | `[ADDR_WIDTH-1:0]` |
| `full` | 輸出 | 1 |
| `afull` | 輸出 | 1 |
| `over` | 輸出 | 1 |
| `rdclk` | 輸入 | 1 |
| `rdrst` | 輸入 | 1 |
| `rd` | 輸入 | 1 |
| `dout` | 輸出 | `[DATA_WIDTH-1:0]` |
| `dval` | 輸出 | 1 |
| `rdcount` | 輸出 | `[ADDR_WIDTH-1:0]` |
| `empty` | 輸出 | 1 |
| `aempty` | 輸出 | 1 |
| `under` | 輸出 | 1 |

</details>

被誰使用：[`dc_fifo_stub`](dc_fifo_stub.md)（`u_dc_fifo`）
