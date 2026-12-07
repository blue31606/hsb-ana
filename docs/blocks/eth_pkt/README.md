# `eth_pkt`

位置：[`HOLOLINK_top`](../README.md) › **`eth_pkt`**（`u_eth_pkt`）

## 功能綜觀

每個 host 埠一份，是封包送進 Ethernet MAC 前的最後一級。

把所有送往這個 host 埠的來源（感測器資料、PTP、RoCE ACK、控制平面回應、PAUSE、bridge）以封包為單位做優先權仲裁，合成一條輸出串流；視設定插入 VLAN tag；MAC 長時間不接收時丟棄資料，並輸出送出封包計數與 PTP 送出通知。

## 方塊圖

[![eth_pkt block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | 本模組的 APB 暫存器：控制字給本層邏輯（資料封包間隔、MAC 逾時等設定），狀態字是送出統計。 |
| `u_data_cmd_arb` | [`axis_arb`](../lib/axis_arb.md) | 優先權仲裁器：在所有送往這個 host 埠的封包來源中選出一個，以封包為單位授權（tlast 前不換），同時輸出被選中的來源索引。 |
| `u_arb_axis_reg` | [`axis_reg`](../lib/axis_reg.md) | 仲裁輸出的暫存級，資料與來源索引一起打一拍 |
| `u_vlan_add` | [`axis_insert`](../lib/axis_insert.md) | 在封包的 byte 12 處插入 4 byte VLAN tag（`0x8100` + `tuser` 的 TCI）… |
| `u_ins_axis_reg` | [`axis_reg`](../lib/axis_reg.md) | 插入 VLAN 之後的輸出暫存級，與來源索引一起輸出。 |
| 本層邏輯：資料封包間隔・MAC 逾時・統計 | — | Data Plane 封包間隔控制、MAC 逾時偵測與統計計數。 |

### `u_reg_map`（s_apb_reg）

本模組的 APB 暫存器：控制字給本層邏輯（資料封包間隔、MAC 逾時等設定），狀態字是送出統計。

### `u_data_cmd_arb`（axis_arb）

優先權仲裁器：在所有送往這個 host 埠的封包來源中選出一個，以封包為單位授權（tlast 前不換），同時輸出被選中的來源索引。

### `u_arb_axis_reg`（axis_reg）

仲裁輸出的暫存級，資料與來源索引一起打一拍；下游停滯過久時，本層邏輯強制它的 ready 為 1 以丟棄資料。

### `u_vlan_add`（axis_insert）

在封包的 byte 12 處插入 4 byte VLAN tag（`0x8100` + `tuser` 的 TCI），只對 `tuser[16]` 為 1 的封包作用。只在 `VLAN_DISABLE = 0` 時存在。

### `u_ins_axis_reg`（axis_reg）

插入 VLAN 之後的輸出暫存級，與來源索引一起輸出。只在 `VLAN_DISABLE = 0` 時存在。

### 本層邏輯：資料封包間隔・MAC 逾時・統計

Data Plane 封包間隔控制、MAC 逾時偵測與統計計數。

詳細說明見「[資料封包間隔・MAC 逾時・統計](eth_pkt-logic.md)」。

## 運作機制

各機制的說明頁：

- [VLAN 插入](eth_pkt-vlan.md)：每個來源用自己的 `tuser`（17 bit：`{插入, TCI}`）決定要不要帶 VLAN

時脈：`i_pclk`（HIF）。

### Data plane 間隔

index 0 每送完一個封包（`tlast` 被接受），下一拍把它的 `tvalid` 與 `tready` 遮掉。因為仲裁是固定優先權，沒有這一拍，連續的影像資料會讓其他來源永遠拿不到匯流排。

### 仲裁

`axis_arb`，`ARB_TYPE = "PRIORITY"`。以封包為單位，封包中途不換來源。`SKID = 5'b01011` 依輸入編號逐位元對應：6 個輸入時是 index 0（DP）、1（PTP）、3（LS）有 skid buffer，2（ACK）、4（pause）、5（bridge）沒有。

### MAC 逾時

```systemverilog
if (!w_arb_axis_tready) tready_cnt <= (tready_cnt == '1) ? '1 : tready_cnt + 1;
else                    tready_cnt <= '0;
drop_pkt <= (tready_cnt == '1);
assign arb_axis_tready = drop_pkt ? '1 : w_arb_axis_tready;
```

下游連續 2^16 拍（模擬時 2^12）不接收，就強制 `tready = 1` 把資料倒掉，直到下游恢復。以 156.25 MHz 計約 0.42 ms。

### VLAN 插入

```systemverilog
assign vlan_tag[31:16] = 16'h8100;
assign vlan_tag[15:0]  = reg_axis_tuser[15:0];   // TCI
assign ins_vlan        = reg_axis_tuser[16];
```

每個來源用自己的 `tuser` 決定要不要帶 VLAN。Data plane 的 `tuser` 來自 VP 設定 RAM 的 `DP_VLAN`；Event 封包來自 `ctrl_evt_vlan`。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只改變本模組自己邏輯的條件：定義了 `SIMULATION`、`else`：未定義 SIMULATION。

設定值：

- `SIMULATION`：各板級都未定義

### `VLAN_DISABLE`

| 值 | RTL 行為 |
|---|---|
| `0` | 仲裁後的封包經 `axis_insert` 插入 4 byte VLAN tag：`{16'h8100, tuser[15:0]}`；是否插入由 `tuser[16]` 決定。 |
| `1` | 仲裁輸出直接接到 `o_axis_*`，不插入 VLAN。 |

| 條件 | 產生的子區塊 |
|---|---|
| 以上條件都不成立（`else`） | `u_vlan_add`（axis_insert）、`u_ins_axis_reg`（axis_reg） |

只改變本模組自己邏輯的條件：`VLAN_DISABLE`。

設定值：

- `VLAN_DISABLE` 預設 `0`
- `HOLOLINK_top` 的 `u_eth_pkt` 傳入 `VLAN_DISABLE`

### `W_DATA`

決定 PTP Delay_Req 偵測（`o_del_req_val`）從輸出資料的哪個位置取欄位：

| 條件 | RTL 行為 |
|---|---|
| `W_DATA == 64` | EtherType 在 `tdata[47:32]`、message type 在 `tdata[51:48]`（第 2 拍），配合 `sop_r`。 |
| `W_DATA >= 128` | EtherType 在 byte 12–13、message type 在 byte 14 的低 4 位（第 1 拍），配合 `sop`。 |
| 其他 | `is_ptp_del_req = 0`、`o_del_req_val = 0`。 |

兩者都要求輸出來源索引 `out_idx == 4`。

只改變本模組自己邏輯的條件：`W_DATA == 64`、`W_DATA >= 128`、以上條件都不成立（`else`）。

設定值：

- `W_DATA` 預設 `64`
- `HOLOLINK_top` 的 `u_eth_pkt` 傳入 ``HOST_WIDTH`

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

| 條件 | 產生的子區塊 |
|---|---|
| 定義了 `ASSERT_ON` | `assert_input_axis`（axis_checker）、`assert_output_axis`（axis_checker） |

設定值：

- `ASSERT_ON`：各板級都未定義

## 暫存器

[暫存器位址與欄位](eth_pkt-regs.md)：`u_reg_map`，共 4 個暫存器。

## 相關

被誰使用：[`HOLOLINK_top`](../README.md)（`u_eth_pkt`）
