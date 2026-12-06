# `axis_arb`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › **`axis_arb`**（`u_inp_axis_arb`）

## 功能綜觀

AXIS 封包仲裁器：多路輸入以封包為單位仲裁成一路輸出，並帶出來源索引。仲裁方式由 `ARB_TYPE` 選擇輪流或優先權；每一路可選擇加輸入暫存。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv)（169 行）。分類：資料路徑・緩衝。

## 方塊圖

[![axis_arb block view](axis_arb.svg)](axis_arb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_in_axis_reg` | [`axis_reg`](axis_reg.md) | 兩種用途、同名的 `axis_reg`：在輸入端，`REG[i] = 1` 時第 i 個輸入的暫存級 |
| `axis_arb` | [`rrarb`](rrarb.md) | 仲裁器本體：`ARB_TYPE = "ROUND_ROBIN"` 時為 `rrarb`（輪流）… |
| `axis_arb` | [`priority_arb`](priority_arb.md) | 仲裁器本體：`ARB_TYPE = "ROUND_ROBIN"` 時為 `rrarb`（輪流）… |
| `u_in_axis_reg` | [`axis_reg`](axis_reg.md) | 兩種用途、同名的 `axis_reg`：在輸入端，`REG[i] = 1` 時第 i 個輸入的暫存級 |
| 本層邏輯「本層邏輯」 | — | `pkt_active` 記住「目前得到授權的輸入正在送一個封包」… |

### `u_in_axis_reg`（axis_reg）

兩種用途、同名的 `axis_reg`：在輸入端，`REG[i] = 1` 時第 i 個輸入的暫存級；在輸出端，仲裁結果（資料與來源索引）的暫存級。

- 輸入來自：埠 `i_axis_*`（i_axis_*）
- 輸出送往：`u_in_axis_reg`（r_axis_*）；`axis_arb`（r_axis_*）；`axis_arb`（r_axis_*）
- 參數：`DWIDTH = W_DATA + W_KEEP + 1 + W_USER`、`SKID = SKID[i]`
- 所在區塊：for（i<N_INPT）；if（REG[i]）
- 原始碼：[L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L62-L65)

### `axis_arb`（rrarb）

仲裁器本體：`ARB_TYPE = "ROUND_ROBIN"` 時為 `rrarb`（輪流），否則為 `priority_arb`（編號小者優先）；封包進行中保持授權。

- 輸入來自：埠 `i_axis_*`（r_axis_*）；`u_in_axis_reg`（r_axis_*）；本層邏輯「本層邏輯」（pkt_active）
- 輸出送往：`u_in_axis_reg`（gnt_idx）
- 參數：`WIDTH = N_INPT`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：if（ARB_TYPE == "ROUND_ROBIN"）
- 原始碼：[L116](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L116-L119)

### `axis_arb`（priority_arb）

仲裁器本體：`ARB_TYPE = "ROUND_ROBIN"` 時為 `rrarb`（輪流），否則為 `priority_arb`（編號小者優先）；封包進行中保持授權。

- 輸入來自：埠 `i_axis_*`（r_axis_*）；`u_in_axis_reg`（r_axis_*）；本層邏輯「本層邏輯」（pkt_active）
- 參數：`WIDTH = N_INPT`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：else
- 原始碼：[L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L129-L132)

### `u_in_axis_reg`（axis_reg）

兩種用途、同名的 `axis_reg`：在輸入端，`REG[i] = 1` 時第 i 個輸入的暫存級；在輸出端，仲裁結果（資料與來源索引）的暫存級。

- 輸入來自：`axis_arb`（gnt_idx）；埠 `i_axis_*`（r_axis_*）；`u_in_axis_reg`（r_axis_*）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；本模組的輸出埠（o_axis_idx_*）
- 參數：`DWIDTH = W_DATA + W_KEEP + 1 + W_USER + W_INDX`
- 原始碼：[L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L155-L157)

### 本層邏輯「本層邏輯」

`pkt_active` 記住「目前得到授權的輸入正在送一個封包」：授權輸入（`gnt_idx`）有 `tvalid` 就設 1，看到同一輸入的 `tlast` 就清 0。這個旗標送回仲裁器（rrarb / priority_arb）當 idle 的反相，讓授權在封包中途不會被換掉——仲裁以封包為單位，而不是以 beat 為單位。

- 輸出送往：`axis_arb`（pkt_active）；`axis_arb`（pkt_active）
- 詳細說明：[本層邏輯](axis_arb-logic.md)

## 運作細節

機制專頁：

- [封包仲裁](axis_arb-arb.md)：每一路可選一級輸入暫存，`pkt_active` 讓仲裁器只在封包之間換人，選中的那一路經輸出 skid 暫存送出，並帶出來源 index。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `REG`

`REG[i] = 1` 時第 i 個輸入先經 `axis_reg`（`SKID[i]` 決定是否有 skid buffer）再進仲裁；`REG[i] = 0` 時直接連線。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `REG[i]` | `u_in_axis_reg`（axis_reg） | [L61–L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L61-L75) |

只有宣告、assign 或 always 的分支：

- 以上條件都不成立（`else`）：[L76–L83](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L76-L83)

設定值：

- `REG` 預設 `'1`

### `ARB_TYPE`

| 值 | RTL 行為 |
|---|---|
| `"ROUND_ROBIN"` | 產生 `rrarb`：輪流授權，`gnt_idx` 由仲裁器直接輸出。 |
| 其他（如 `"PRIORITY"`） | 產生 `priority_arb`：編號小的輸入優先；`gnt_idx` 由 one-hot `gnt` 轉換成索引。 |

兩種仲裁器都在封包進行中（`pkt_active`）保持授權，直到 tlast；`STICKY_EN` 傳給兩者。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `ARB_TYPE == "ROUND_ROBIN"` | `axis_arb`（rrarb） | [L115–L127](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L115-L127) |
| 以上條件都不成立（`else`） | `axis_arb`（priority_arb） | [L128–L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L128-L148) |

設定值：

- `ARB_TYPE` 預設 `"ROUND_ROBIN"`
- `eth_pkt` 的 `u_data_cmd_arb` 傳入 `"PRIORITY"`
- `rx_ls_parser` 的 `u_inp_axis_arb` 傳入 `"ROUND_ROBIN"`
- `rx_ls_parser` 的 `u_out_axis_arb` 傳入 `"ROUND_ROBIN"`

## 參考

<details markdown="1"><summary>參數（7）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_INPT` | `2` | Number of AXI stream inputs |
| `W_DATA` | `64` | Width of AXI stream interfaces in bits, byte align |
| `W_USER` | `1` |  |
| `ARB_TYPE` | `"ROUND_ROBIN"` | ROUND_ROBIN or PRIORITY |
| `SKID` | `'1` |  |
| `REG` | `'1` |  |
| `STICKY_EN` | `0` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`eth_pkt`](../eth_pkt/README.md) | [`u_data_cmd_arb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L117) | `N_INPT = N_INPT`、`W_DATA = W_DATA`、`W_USER = W_USER`、`ARB_TYPE = "PRIORITY"`、`SKID = 5'b01011` |
| [`rx_ls_parser`](../rx_ls_parser/README.md) | [`u_inp_axis_arb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L151) | `N_INPT = NUM_HOST`、`W_DATA = AXI_LS_DWIDTH`、`W_USER = AXI_UWIDTH+NUM_LS_RX_INST`、`ARB_TYPE = "ROUND_ROBIN"`、`SKID = '1` |
| [`rx_ls_parser`](../rx_ls_parser/README.md) | [`u_out_axis_arb`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_ls_parser.sv#L363) | `N_INPT = NUM_LS_TX_INST`、`W_DATA = AXI_LS_DWIDTH`、`W_USER = W_NUM_HOST+AXI_UWIDTH`、`ARB_TYPE = "ROUND_ROBIN"`、`SKID = '1` |

</details>

<details markdown="1"><summary>連線明細（12）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_in_axis_reg` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `axis_arb` | `u_in_axis_reg` | gnt_idx | `gnt_idx` |
| `i_axis_*（輸入）` | `u_in_axis_reg` | i_axis_* | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `i_axis_*（輸入）` | `u_in_axis_reg` | r_axis_* | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |
| `i_axis_*（輸入）` | `axis_arb` | r_axis_* | `r_axis_tvalid` |
| `i_axis_*（輸入）` | `axis_arb` | r_axis_* | `r_axis_tvalid` |
| `u_in_axis_reg` | `其他（輸出）` | o_axis_idx_* | `o_axis_idx` |
| `u_in_axis_reg` | `u_in_axis_reg` | r_axis_* | `r_axis_tdata`、`r_axis_tkeep`、`r_axis_tlast`、`r_axis_tuser`、`r_axis_tvalid` |
| `u_in_axis_reg` | `axis_arb` | r_axis_* | `r_axis_tvalid` |
| `u_in_axis_reg` | `axis_arb` | r_axis_* | `r_axis_tvalid` |
| `本層邏輯` | `axis_arb` | pkt_active | `pkt_active` |
| `本層邏輯` | `axis_arb` | pkt_active | `pkt_active` |

</details>

<details markdown="1"><summary>埠（15）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_axis_tvalid` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tlast` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tdata` | 輸入 | `[W_DATA-1:0]` |
| `i_axis_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `i_axis_tuser` | 輸入 | `[W_USER-1:0]` |
| `o_axis_tready` | 輸出 | `[N_INPT-1:0]` |
| `o_axis_idx` | 輸出 | `[W_INDX-1:0]` |
| `o_axis_tvalid` | 輸出 | 1 |
| `o_axis_tlast` | 輸出 | 1 |
| `o_axis_tdata` | 輸出 | `[W_DATA-1:0]` |
| `o_axis_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `o_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `i_axis_tready` | 輸入 | 1 |

</details>

被誰使用：[`eth_pkt`](../eth_pkt/README.md)（`u_data_cmd_arb`）；[`rx_ls_parser`](../rx_ls_parser/README.md)（`u_inp_axis_arb`、`u_out_axis_arb`）
