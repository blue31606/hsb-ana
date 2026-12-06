# `eth_pkt`

位置：[`HOLOLINK_top`](../README.md) › **`eth_pkt`**（`u_eth_pkt`）

每個 host 埠一份，封包進 MAC 前的最後一級：`u_data_cmd_arb` 以封包為單位做 6 埠固定優先權仲裁（0 DP、1 PTP、2 ACK、3 LS、4 PAUSE、5 Bridge），`u_vlan_add` 依 `tuser` 插入 VLAN。

原始碼：[`fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv)（385 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![eth_pkt block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [VLAN 插入](eth_pkt-vlan.md) | 每個來源用自己的 `tuser`（17 bit：`{插入, TCI}`）決定要不要帶 VLAN |
| [DP 間隔・MAC 逾時・統計](eth_pkt-logic.md) | Data Plane 封包間隔控制、MAC 逾時偵測與統計計數。 |
| [暫存器](eth_pkt-regs.md) | `u_reg_map` 的位址與用途；總表 4 個暫存器 |

## 說明

每個 host 埠一份，是封包進 MAC 前的最後一級：6 個來源做封包級優先權仲裁，視需要插入 VLAN tag，並在 MAC 長時間不接收時丟棄資料。

| 項目 | 值 |
|---|---|
| 原始碼 | [`eth_pkt/eth_pkt.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv)（384 行） |
| 實例 | [`HOLOLINK_top.sv#L966`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L966) |
| 時脈 | `i_pclk`（HIF） |

### 參數

| 參數 | 傳入 | 說明 |
|---|---|---|
| `N_INPT` | `PORT_NUM = 6` | |
| `W_DATA` | `HOST_WIDTH` | |
| `W_USER` | `VLAN_TUSER = 17` | `{插入 VLAN, TCI[15:0]}` |
| `VLAN_DISABLE` | | |

### 介面

| 方向 | 名稱 | 說明 |
|---|---|---|
| in | `i_axis_*[N_INPT]` | 6 個來源，順序見下表 |
| out | `o_axis_*` | → MAC |
| out | `o_pkt_inc` | 每送出一個封包脈衝一次 → `bootp` |
| out | `o_ptp_val` | PTP（index 1）封包送完的脈衝 → `ptp_top` 打 TX 時間戳 |
| out | `o_del_req_val` | PTP Delay_Req 送出（Bridge 用）。判斷條件是 `out_idx == 4`（輸入 4 是 PAUSE，輸入 5 是 Bridge） |

| Index | 來源 |
|---|---|
| 0 | Data Plane（`dp_pkt_top`） |
| 1 | PTP |
| 2 | RoCE ACK/NAK |
| 3 | LS 回應（ECB / BOOTP / ARP / Ping / Event / Loopback） |
| 4 | 802.3x PAUSE |
| 5 | Bridge |

### 內部結構

```mermaid
flowchart LR
  IN(["i_axis_*[0..5]"])
  BUB["Data plane 間隔<br/>每個 dp 封包後遮 1 拍"]
  ARB["axis_arb PRIORITY<br/>封包級，index 小優先"]
  TO["MAC 逾時<br/>tready 低 2^16 拍 → 強制丟棄"]
  REG["axis_reg"]
  VI["axis_insert<br/>byte 12 插入 VLAN"]
  OUT(["o_axis_* → MAC"])
  IN --> BUB --> ARB --> TO --> REG --> VI --> OUT
```

### 行為

#### 1. Data plane 間隔

[L98–L110](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L98-L110)：index 0 每送完一個封包（`tlast` 被接受），下一拍把它的 `tvalid` 與 `tready` 遮掉。因為仲裁是固定優先權，沒有這一拍，連續的影像資料會讓其他來源永遠拿不到匯流排。

#### 2. 仲裁

`axis_arb`，`ARB_TYPE = "PRIORITY"`（[L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L117)）。以封包為單位，封包中途不換來源。`SKID = 5'b01011` 依輸入編號逐位元對應：6 個輸入時是 index 0（DP）、1（PTP）、3（LS）有 skid buffer，2（ACK）、4（pause）、5（bridge）沒有。

#### 3. MAC 逾時

[L180–L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L180-L201)：

```systemverilog
if (!w_arb_axis_tready) tready_cnt <= (tready_cnt == '1) ? '1 : tready_cnt + 1;
else                    tready_cnt <= '0;
drop_pkt <= (tready_cnt == '1);
assign arb_axis_tready = drop_pkt ? '1 : w_arb_axis_tready;
```

下游連續 2^16 拍（模擬時 2^12）不接收，就強制 `tready = 1` 把資料倒掉，直到下游恢復。以 156.25 MHz 計約 0.42 ms。

#### 4. VLAN 插入

[L246–L280](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L246-L280)：

```systemverilog
assign vlan_tag[31:16] = 16'h8100;
assign vlan_tag[15:0]  = reg_axis_tuser[15:0];   // TCI
assign ins_vlan        = reg_axis_tuser[16];
```

每個來源用自己的 `tuser` 決定要不要帶 VLAN。Data plane 的 `tuser` 來自 VP 設定 RAM 的 `DP_VLAN`；Event 封包來自 `ctrl_evt_vlan`。

### 暫存器

基底 `0x0200_0100 + host × 0x1_0000`（[all-registers.md](../system/registers.md#區塊總覽)）：`eth_pkt_scratch`（0x00）、`eth_pkt_ctrl`（0x04）、`eth_pkt_hp_cnt`（0x08）、`eth_pkt_stat`（0x80）。各位元意義本文件沒有分析。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_INPT` | `7` |  |
| `W_DATA` | `64` |  |
| `W_USER` | `17` |  |
| `VLAN_DISABLE` | `0` |  |
| `SYNC_CLK` | `0` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `SIMULATION`：[L163–L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L163-L165)、[L329–L331](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L329-L331)、[L364–L366](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L364-L366)
- `else`：未定義 SIMULATION：[L165–L167](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L165-L167)

設定值：

- `SIMULATION`：各板級都未定義

### `VLAN_DISABLE`

| 值 | RTL 行為 |
|---|---|
| `0` | 仲裁後的封包經 `axis_insert` 插入 4 byte VLAN tag：`{16'h8100, tuser[15:0]}`；是否插入由 `tuser[16]` 決定。 |
| `1` | 仲裁輸出直接接到 `o_axis_*`，不插入 VLAN。 |

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 以上條件都不成立（`else`） | `u_vlan_add`（axis_insert）、`u_ins_axis_reg`（axis_reg） | [L239–L297](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L239-L297) |

只有宣告、assign 或 always 的分支：

- `VLAN_DISABLE`：[L231–L239](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L231-L239)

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

只有宣告、assign 或 always 的分支：

- `W_DATA == 64`：[L301–L304](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L301-L304)
- `W_DATA >= 128`：[L305–L308](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L305-L308)
- 以上條件都不成立（`else`）：[L309–L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L309-L312)

設定值：

- `W_DATA` 預設 `64`
- `HOLOLINK_top` 的 `u_eth_pkt` 傳入 ``HOST_WIDTH`

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `ASSERT_ON` | `assert_input_axis`（axis_checker）、`assert_output_axis`（axis_checker） | [L316–L381](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L316-L381) |

設定值：

- `ASSERT_ON`：各板級都未定義

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_eth_pkt`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L972) | `N_INPT = PORT_NUM`、`W_DATA = `HOST_WIDTH`、`W_USER = VLAN_TUSER`、`VLAN_DISABLE = VLAN_DISABLE`、`SYNC_CLK = SYNC_CLK_HIF_APB` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) |  | [L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L59-L64) |
| `u_data_cmd_arb` | [`axis_arb`](../lib/axis_arb.md) |  | [L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L111-L117) |
| `u_arb_axis_reg` | [`axis_reg`](../lib/axis_reg.md) |  | [L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L218-L220) |
| `u_vlan_add` | [`axis_insert`](../lib/axis_insert.md) | else | [L258](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L258-L262) |
| `u_ins_axis_reg` | [`axis_reg`](../lib/axis_reg.md) | else | [L281](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L281-L283) |
| `assert_input_axis` | [`axis_checker`](../lib/axis_checker.md) | `ifdef ASSERT_ON`；for（i < N_INPT）；assertion，不畫 | [L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L322-L334) |
| `assert_output_axis` | [`axis_checker`](../lib/axis_checker.md) | `ifdef ASSERT_ON`；assertion，不畫 | [L357](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L357-L369) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_data_cmd_arb` | `u_arb_axis_reg` | arb_axis_*、arb_idx_* | `arb_axis_tdata`、`arb_axis_tkeep`、`arb_axis_tlast`、`arb_axis_tuser`、`arb_axis_tvalid`、`arb_idx` |
| `u_arb_axis_reg` | `u_ins_axis_reg` | arb_pipe_* | `arb_pipe` |
| `u_arb_axis_reg` | `其他（輸出）` | o_del_req_val | `o_del_req_val` |
| `u_ins_axis_reg` | `其他（輸出）` | o_del_req_val | `o_del_req_val` |
| `u_reg_map` | `DP 間隔・MAC 逾時・統計` | ctrl_reg | `ctrl_reg` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_data_cmd_arb` | i_axis_*、i_axis_tvalid_mux_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid_mux` |
| `u_vlan_add` | `u_ins_axis_reg` | ins_axis_* | `ins_axis_tdata`、`ins_axis_tkeep`、`ins_axis_tlast`、`ins_axis_tvalid` |
| `u_ins_axis_reg` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `u_arb_axis_reg` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_arb_axis_reg` | `u_vlan_add` | reg_axis_*<br/>＋ins_vlan、vlan_tag_be | `ins_vlan`、`reg_axis_tdata`、`reg_axis_tkeep`、`reg_axis_tlast`、`reg_axis_tvalid`、`vlan_tag_be` |
| `DP 間隔・MAC 逾時・統計` | `其他（輸出）` | o_pkt_inc、o_ptp_val | `o_pkt_inc`、`o_ptp_val` |
| `DP 間隔・MAC 逾時・統計` | `u_reg_map` | stat_reg | `stat_reg` |

</details>

## 埠

<details><summary>21 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `o_ptp_val` | 輸出 | 1 |
| `o_del_req_val` | 輸出 | 1 |
| `o_pkt_inc` | 輸出 | 1 |
| `i_axis_tvalid` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tlast` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tdata` | 輸入 | `[W_DATA-1:0]` |
| `i_axis_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `i_axis_tuser` | 輸入 | `[W_USER-1:0]` |
| `o_axis_tready` | 輸出 | `[N_INPT-1:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[W_DATA-1:0]` |
| `o_axis_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `o_axis_tuser` | 輸出 | 1 |
| `i_axis_tready` | 輸入 | 1 |

</details>

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_eth_pkt`
