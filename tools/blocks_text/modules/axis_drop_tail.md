### `axis_drop_tail`

去掉尾端 `DROP_WIDTH` bit。用 `⌈DROP_WIDTH/DWIDTH⌉ + 1` 級延遲線，看到 `tlast` 後回頭調整最後一兩拍的 `tkeep` / `tlast`；最後一拍全部屬於被丟的部分時整拍不送。**沒有 `tready`**。
