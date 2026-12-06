# `edge_to_pulse`

位置：[`HOLOLINK_top`](../README.md) › [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md) › **`edge_to_pulse`**（`uart_int_pulse_gen`）

## 功能綜觀

偵測輸入的上升沿，輸出單拍脈衝。

原始碼：[`fpga/nv_hsb_ip/misc/edge_to_pulse.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/edge_to_pulse.sv)（81 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![edge_to_pulse block view](edge_to_pulse.svg)](edge_to_pulse.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 內部運作

把輸入電位的邊緣轉成脈衝。每個 bit 打一拍後與本拍比較：`EDGE_TYPE` = `RISING` 偵測上升、`FALLING` 偵測下降、其他值兩者都偵測。偵測到的那一拍立即輸出（組合路徑），`PULSE_WIDTH` > 1 時再由計數器延長到共 `PULSE_WIDTH` 拍。用在 `uart_ctrl_fsm`，把 APB 寫入的控制位元變成單拍觸發。

## 參考

<details markdown="1"><summary>參數（3）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `WIDTH` | `1` |  |
| `PULSE_WIDTH` | `1` |  |
| `EDGE_TYPE` | `"RISING"` | "RISING" \| "FALLING" \| "BOTH" |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md) | [`uart_int_pulse_gen`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/uart/uart_ctrl_fsm.sv#L500) | `WIDTH = 5`、`PULSE_WIDTH = 1`、`EDGE_TYPE = "RISING"` |

</details>

<details markdown="1"><summary>埠（4）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_edge` | 輸入 | `[WIDTH-1:0]` |
| `o_pulse` | 輸出 | `[WIDTH-1:0]` |

</details>

被誰使用：[`uart_ctrl_fsm`](../uart_ctrl_fsm/README.md)（`uart_int_pulse_gen`）
