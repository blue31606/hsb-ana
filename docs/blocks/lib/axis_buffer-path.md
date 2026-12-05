# `axis_buffer`：路徑與 WAIT2SEND

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › **路徑與 WAIT2SEND**

寬度只在兩端轉換（輸入端放寬、輸出端縮窄），中間 FIFO 可單時脈或跨時脈；`WAIT2SEND` 用寫入與讀出兩端的封包計數判斷FIFO 裡有沒有完整封包。

[![路徑與 WAIT2SEND](axis_buffer-path.svg)](axis_buffer-path.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。
