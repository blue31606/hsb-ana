# `axis_reg`：skid

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`axis_reg`](axis_reg.md) › **skid**

一級 AXIS 暫存。`SKID = 1`（預設）時有兩格：輸出暫存 `r` 卡住時，上游在同一拍已經送出的 beat 由 `sr` 接住，`tready` 下一拍才降下來，所以 `tready` 也是暫存器輸出，下游的 ready 不會一路組合傳到上游；`r` 送出時從 `sr` 補回，輸出沒有空拍。`SKID = 0` 時只有一格，`tready` 直接由下游 ready 組合而成。

[![skid](axis_reg-skid.svg)](axis_reg-skid.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。
