# 工具

產生與檢查 [docs/blocks](../docs/blocks/README.md)。docs/blocks 底下的檔案都由這裡產生，請改這裡的來源。

| 檔案 | 用途 |
|---|---|
| `gen_blocks.py` | 解析 `nv_hsb_ip` 的 RTL，為 `HOLOLINK_top` 以下每個模組產生一頁（統一格式）、方塊圖 SVG 與 `viewer.html`；`--write` 寫入，不加則只檢查是否最新 |
| `blockdraw.py`、`elk_layout.js` | 排版與繪圖：Eclipse Layout Kernel（elkjs）分層排版，資料由左到右、連線只有水平與垂直；沒有子 instance 的模組畫成符號圖（輸入在左、輸出在右） |
| `blocks_notes.py` | 人工註解：各模組本層邏輯的名稱、模式名稱、控制關係、用途說明、細節圖的掛載（`details`：短名 `title`、檔名用的 `slug`），本層邏輯的說明（`LOGIC_DESC`，`detail:<slug>` 表示由細節頁說明），以及方塊顏色的分類規則（`CATEGORIES`） |
| `blocks_detail.py` | 手繪的細節圖（FSM、header 組裝、VLAN 插入與移除、skid、仲裁、packetizer 排程等） |
| `blocks_text/modules/<module>.md` | 模組頁的「說明」與「注意事項」（以一行 `## 注意事項` 分開）；`_lib.md` 是 lib 目錄頁的說明 |
| `blocks_text/system/*.md` | 系統層級頁面（架構、流程、效能、板級、位址、暫存器、CDC、參考設計、模擬環境、問題清單） |
| `blocks_text/timing/*.svg` | 逐拍時序圖 |
| `blocks_viewer.html` | `viewer.html` 的樣板 |
| `check_links.py` | 檢查 docs/blocks 的連結：相對連結與錨點存在；原始碼連結的 commit、行號範圍與識別字 |
| `reviewed.txt`、`reviewed.py` | 人工確認過的原始碼連結（識別字不在引用行內，但引用正確） |
| `check_all.py` | 依序執行 `gen_blocks.py` 與 `check_links.py` |

`blocks_text/` 的文字裡，`(@/路徑)` 形式的連結以 docs/blocks 為起點，產生時換成相對路徑。問題條目寫成 `### <ID>` 加一行 `**等級**｜問題`，產生器據此建立[問題索引](../docs/blocks/system/issues.md)。
