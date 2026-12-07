# `edge_to_pulse`

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md) › **`edge_to_pulse`**（`uart_int_pulse_gen`）

## 功能綜觀

**偵測輸入的上升沿，輸出單拍脈衝。**

## 方塊圖

[![edge_to_pulse block view](edge_to_pulse.svg)](edge_to_pulse.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**把輸入電位的邊緣轉成脈衝。** 每個 bit 打一拍後與本拍比較：`EDGE_TYPE` = `RISING` 偵測上升、`FALLING` 偵測下降、其他值兩者都偵測。偵測到的那一拍立即輸出（組合路徑），`PULSE_WIDTH` > 1 時再由計數器延長到共 `PULSE_WIDTH` 拍。用在 `uart_ctrl_fsm`，把 APB 寫入的控制位元變成單拍觸發。

## 相關

被誰使用：[`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)（`uart_int_pulse_gen`）
