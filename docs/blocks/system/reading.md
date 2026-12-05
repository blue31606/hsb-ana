# 圖的讀法

[← top view](../README.md)

**擺放**：資料由左往右流。本模組的輸入埠固定在最左欄、輸出埠在最右欄（灰色圓角框）；其餘方塊依資料流分欄，讓每條線跨過的欄數最少，同一欄由上往下排，盡量和上游方塊對齊。同一欄的方塊靠左對齊、寬度相同（以 40 px 為單位），排成整齊的格子；一側接了很多線的方塊會加高，讓每條線有自己的位置。沒有 axis / APB 連線的 instance 集中在圖下方另一區。`ifdef 與 generate if 的條件畫成虛線框（框的標題是條件，最多兩層，例如 `ifndef BRIDGE_IF_INST › ifdef SENSOR_TX_IF_INST`），同一欄上下相鄰、條件相同的方塊共用一個框；框是排版完成後才畫上的，不會打亂對齊。generate for 的方塊畫成疊框，迴圈寫在方塊的灰字（`× N_HOST` 表示每個 host 埠一份）。

**連線**：只有水平與垂直兩種走向。線的第一段或最後一段如果能和方塊側邊對齊，就把接點移過去畫成直線；要換列時先水平直走，到目標那一欄前的通道才轉彎（垂直段放在通道右側 16 px 處，同一通道再有別的線就每條往左 10 px），最後短短一段進入方塊。兩條線交叉時，水平線以小半圓跳過垂直線，表示兩者沒有相連。標籤放在線從來源出發的那一段，避開其他線、方塊與標籤。

| 線 | 意思 |
|---|---|
| 黑色粗線 | axis。標籤是 bus 名稱（net 名稱去掉 `tdata`、`tvalid` 等欄位，例如 `tx_axis_*`）；下一行「＋」後面是同一對方塊之間的其他訊號，兩條以內寫名字，更多寫「某訊號 等 N 條」 |
| 藍線 | APB |
| 棕線 | 人工註解補上的控制關係（[`tools/blocks_notes.py`](../../../tools/blocks_notes.py)），例如 FSM 讀寫哪個 RAM |
| 灰色細虛線 | 其他訊號。全部列在每頁的「連線明細」，圖上只在它是兩部分之間唯一的連接時畫一條 |

**顏色**：方塊的顏色代表模組的功能，和層級無關；本身還有子 instance 的模組用雙框表示（點了會到它的頁面）。方框內第一行是 instance 名稱，第二行是 module。

| 顏色 | 代表 | 例 |
|---|---|---|
| `#fbe7d3` | 時間・同步・reset | `ptp_top`、`data_sync`、`streaming_cdc`、`reset_gen` |
| `#ece4f7` | 周邊介面 | `i2c_ctrl_fsm`、`spi_ctrl_fsm`、`uart_ctrl_fsm` |
| `#e6f3dc` | 控制・暫存器（APB） | `s_apb_reg`、`apb_intc_top`、`glb_ctrl_top`、`sys_init` |
| `#dcf2ee` | 緩衝・記憶體 | `axis_buffer`、`sc_fifo`、`axis_reg` |
| `#f0f0f0` | 測試・資料產生 | `data_gen`、`axis_checker` |
| `#dfeafa` | 封包資料路徑 | `rx_parser`、`packetizer_top`、`dp_pkt_top`、`eth_pkt`，以及其他沒有列在上面的模組 |
| `#fff3d6` 六角形 | 本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自人工註解 | header FSM、狀態 RAM |
| `#eeeeee` 圓角框 | 本模組的埠 | `i_hif_axis_*` |

沒有子 instance 的模組畫成符號圖：中間是模組，左邊是輸入埠、右邊是輸出埠，同一個 axis bus 或 APB 合成一個框；時脈與 reset 只列在頁面的埠表。右上角有三角形的方塊表示它有細節圖。圖上每個方塊都可以點：instance 連到該模組的頁面；黃色六角形（本層邏輯）連到解釋它的頁面（細節圖，或列出用途、進出訊號與原始碼行號的說明頁）；暫存器方塊（`s_apb_reg`、`s_apb_ram`）連到所在模組的暫存器表；細節圖裡寫到 instance 或模組名稱的方塊也連到該模組。

連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。細節圖另有自己的圖例，畫在圖下方。

**頁面的順序**（每頁都一樣）：位置（從 `HOLOLINK_top` 往下的路徑）→ 用途 → 原始碼 → 方塊圖 → 細節（連到細節頁、本層邏輯頁、暫存器頁）→ 說明 → 注意事項 → Instance（含連線明細）→ 埠 → 被誰使用。說明與注意事項是人工整理的文字，其餘由 [`tools/gen_blocks.py`](../../../tools/gen_blocks.py) 從固定 commit 的原始碼產生。細節頁的檔名一律是 `<模組>-<短名>.md`（例如 `dp_pkt_top-fsm`、`eth_pkt-vlan`、`axis_reg-skid`），暫存器頁是 `<模組>-regs.md`，標題是「`模組`：短名」。

