# `priority_arb`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › **`priority_arb`**（`axis_arb`）

## 功能綜觀

優先權仲裁器：與 `rrarb` 相同的鎖定規則，換人時選編號最小的請求者。

原始碼：[`fpga/nv_hsb_ip/misc/priority_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv)（93 行）。分類：資料路徑・緩衝。

## 方塊圖

[![priority_arb block view](priority_arb.svg)](priority_arb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 內部運作

機制專頁：

- [grant 規則](priority_arb-grant.md)：與 `rrarb` 同樣的 lock 規則，挑新的時取 index 最小的 req。

固定優先權仲裁加上鎖定：`out` 是 `req` 的 find-first（最低位優先）。上一拍的授權 `gnt_d1` 若仍在請求，或 `STICKY_EN` 時匯流排不是 idle，就鎖住沿用 `gnt_d1`；不鎖且非 idle 時輸出 0（等目前封包結束）；idle 時才給新的最高優先請求。換句話說：封包進行中不換人，封包之間才重新比優先權。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `ASSERT_ON`：[L67–L91](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv#L67-L91)

設定值：

- `ASSERT_ON`：各板級都未定義

### `PORT_EN`

SVA 區塊：`PORT_EN[r] = 1` 的輸入才檢查請求會撤銷、授權鎖定等 assertion。

只有宣告、assign 或 always 的分支：

- `PORT_EN[r]`：[L75–L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv#L75-L89)

設定值：

- `PORT_EN` 預設 `{WIDTH{1'b1}}`

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 未定義 `SIMULATION`：[L76–L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv#L76-L80)

設定值：

- `SIMULATION`：各板級都未定義

### `STICKY_EN`

SVA 區塊：`STICKY_EN = 0` 時額外檢查「有授權必有請求」。

只有宣告、assign 或 always 的分支：

- `!STICKY_EN`：[L84–L88](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv#L84-L88)

設定值：

- `STICKY_EN` 預設 `0`
- `axis_arb` 的 `axis_arb` 傳入 `STICKY_EN`

## 參考

<details markdown="1"><summary>參數（3）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `WIDTH` | `1` |  |
| `STICKY_EN` | `0` |  |
| `PORT_EN` | `{WIDTH{1'b1}}` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md) | [`u_priority_arb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ctrl_bus_evt/ctrl_bus_evt_fsm.sv#L167) | `WIDTH = W_EVENT` |
| [`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md) | [`u_priority_arb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L121) | `WIDTH = N_INPT` |
| [`axis_arb`](axis_arb.md) | [`axis_arb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L132) | `WIDTH = N_INPT`、`STICKY_EN = STICKY_EN` |

</details>

<details markdown="1"><summary>埠（5）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `idle` | 輸入 | 1 |
| `req` | 輸入 | `[WIDTH-1:0]` |
| `gnt` | 輸出 | `[WIDTH-1:0]` |

</details>

被誰使用：[`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)（`u_priority_arb`）；[`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md)（`u_priority_arb`）；[`axis_arb`](axis_arb.md)（`axis_arb`）
