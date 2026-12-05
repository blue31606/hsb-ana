### `axis_drop`

去掉開頭 `DROP_WIDTH` bit。`VAL_BITS = DROP_WIDTH mod DWIDTH`；之後每個輸出 beat = `{本拍[VAL_BITS-1:0], 前一拍[DWIDTH-1:VAL_BITS]}`，最後可能多送一拍（`SEND_PAD`）。輸出是組合邏輯，`tready` 直接傳遞。
