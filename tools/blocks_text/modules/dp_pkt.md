## 注意事項

### DP-9

**低**｜不檢查 VP `tvalid`，VP 中途斷流時把無效資料當 payload

- 觸發條件：違反 VP 契約（正常情況下 `virtual_port` 的閘控避免）
- 確認方法：R
- 建議修正：加 assertion；payload 讀取時 `tvalid` 為 0 就設錯誤旗標

### NT-6

**註**｜`ROCE_WR_IMM` 死碼；檔頭的設定 RAM 註解過時；`dp_pkt_1722B` 暫存器沒有使用；`dp_pkt_len` reset 值只用低 8 bit
