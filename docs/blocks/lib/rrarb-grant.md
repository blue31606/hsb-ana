# `rrarb`：grant 規則

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › [`rrarb`](rrarb.md) › **grant 規則**

上一拍的持有者 req 還在就繼續給它；不在且 `idle` 時才挑新的：round-robin 從 `ptr` 起找第一個 req（8 個一組分層搜尋），`ptr` 移到這次 grant 的下一個。何時算 `idle` 由使用端決定。

[![grant 規則](rrarb-grant.svg)](rrarb-grant.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。
