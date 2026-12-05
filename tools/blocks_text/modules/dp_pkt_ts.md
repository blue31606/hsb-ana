## 注意事項

### DP-10

**低**｜每 VP 4 筆的 SOF 時間戳環狀 RAM 用 2-bit 指標，沒有滿的檢查：第 5 個未讀的 SOF 覆寫最舊的一筆，該 frame 的 metadata 拿到 4 個 frame 之後的時間戳（之後的 frame 不受影響）。前端 `reg_fifo` 滿時不寫入，SOF 遺失

- 觸發條件：一個 VP 累積超過 4 個未送 metadata 的 frame
- 確認方法：R
- 建議修正：寫指標追上讀指標時設溢位旗標到狀態暫存器
