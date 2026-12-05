# hsb-ana — NVIDIA Holoscan Sensor Bridge FPGA IP 分析

NVIDIA Holoscan Sensor Bridge（HSB）FPGA IP（`fpga/nv_hsb_ip`）的分析，全部放在 **[docs/blocks](docs/blocks/README.md)**：從 `HOLOLINK_top` 的 top view 開始，每個 instance 都可以一直往下點到沒有子 instance 的模組；每個模組一頁，頁面格式都一樣。

| 從這裡開始 | |
|---|---|
| [Top view：`HOLOLINK_top`](docs/blocks/README.md) | 頂層方塊圖與系統層級頁面的入口（架構、流程、效能、板級、暫存器、問題清單） |
| [圖的讀法](docs/blocks/system/reading.md) | 顏色、擺放、連線的規則與頁面順序 |
| [問題清單](docs/blocks/system/issues.md) | 讀 RTL 發現的問題索引，內容在各模組頁的「注意事項」 |
| [`viewer.html`](docs/blocks/viewer.html) | 全部的圖放在一頁：可拖曳、縮放，點方塊換到該模組（下載後用瀏覽器開啟） |

## 分析基準

| 項目 | 值 |
|---|---|
| 上游 repo | [nvidia-holoscan/holoscan-sensor-bridge](https://github.com/nvidia-holoscan/holoscan-sensor-bridge) |
| 版本 | 3.0.0 |
| Commit | [`41cecaa`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/tree/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8)（2026-11-09） |
| IP 版本常數 | `HOLOLINK_REV = 16'h2609` |

所有原始碼連結都固定在這個 commit。問題與修正草稿都只讀過 RTL，沒有經過模擬或硬體確認。

## 每一頁的內容

位置（從 `HOLOLINK_top` 往下的 instance 路徑）→ 用途 → 原始碼 → 方塊圖 → 細節圖 → 說明 → 注意事項 → Instance（含連線明細）→ 埠 → 被誰使用。

方塊圖、Instance、埠、連線由 [`tools/gen_blocks.py`](tools/gen_blocks.py) 從原始碼產生；說明、注意事項與細節圖是人工整理，放在 [`tools/`](tools/README.md)（`blocks_text/`、`blocks_detail.py`、`blocks_notes.py`），由產生器插入頁面。docs/blocks 底下的檔案都是產生的，修改請改 `tools/` 裡的來源再重新產生。

## 重新產生與檢查

需要 Python 3、node 與 elkjs（`npm install elkjs`）。

```
python3 tools/check_all.py <holoscan-sensor-bridge 路徑>           # 檢查
python3 tools/check_all.py <holoscan-sensor-bridge 路徑> --regen   # 重新產生 docs/blocks 後檢查
```

檢查兩件事：docs/blocks 與產生器的輸出一致；所有連結正確（相對連結與錨點存在，原始碼連結指向固定 commit、行號在檔案範圍內，且引用的行含有文字中提到的識別字；人工確認過的例外列在 `tools/reviewed.txt`）。
