## 注意事項

### BR-8

**中（啟用時）**｜未命中時輸出 `ram[0]`；CAM 填滿 64 筆後，未知目的位址都送往 entry 0 的埠

- 觸發條件：SIF 端學到 64 個以上 MAC
- 確認方法：R
- 建議修正：`routing_table` 依 `cam_data_val` 決定，未命中時丟棄
