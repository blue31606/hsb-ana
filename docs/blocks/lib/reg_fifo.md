# `reg_fifo`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › **`reg_fifo`**（`crc_buffer`）

## 功能綜觀

以暫存器實作的小型 FIFO（深度小），用於排隊少量請求或結果。

## 方塊圖

[![reg_fifo block view](reg_fifo.svg)](reg_fifo.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

用暫存器串成的小 FIFO（預設深度 2），不用 RAM。資料從 `reg_fifo[0]`（= `din`）往 `reg_fifo[DEPTH]` 推進，每一級在「它後面還有空位」時才前進（`reg_en[i] = !(&reg_valid[DEPTH+1:i])`），讀取時最後一級空出來，整串往前移。輸出 `dout` 永遠是最後一級，`dval` 表示它有效（first-word fall-through）。`full` / `empty` 是組合輸出；`over` / `under` 標出滿時寫、空時讀。用在 `dp_pkt_ts`（時間戳）與 `ctrl_bus_evt_fsm`（事件向量）。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

只改變本模組自己邏輯的條件：定義了 `ASSERT_ON`。

設定值：

- `ASSERT_ON`：各板級都未定義

## 相關

被誰使用：[`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)（`u_reg_fifo`）；[`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md)（`u_reg_fifo`）；[`roce_icrc`](roce_icrc.md)（`crc_buffer`）
