# `ptp_ingress`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_ingress`**（`u_ptp_ingress`）

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_ingress.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv)（228 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![ptp_ingress block view](ptp_ingress.svg)](ptp_ingress.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](ptp_ingress-logic.md) | PTP 收進路徑：`axis_to_ptp` 把收到的 PTP 封包收成一個寬向量 `ptp_ingress_data`… |

## 運作

PTP 收進路徑：`axis_to_ptp` 把收到的 PTP 封包收成一個寬向量 `ptp_ingress_data`，這裡把它按 byte 拆成陣列 `o_ptp_ingress_data` 給後續解析。`ptp_done` 固定為 1，表示使用端隨時可接收，向量不會卡住。每收到一個 PTP 訊息（`ptp_ingress_vld`）時把該封包的 `tuser`（時間戳相關旗標）鎖存，輸出成 `o_inp_axis_tuser`。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `KEEP_WIDTH` | `AXI_DWIDTH/8` |  |
| `W_USER` | `17` |  |
| `HIF_CLK_FREQ` | `156250000` |  |
| `PTP_CLK_FREQ` | `100000000` |  |
| `PTP_INGRESS_WIDTH` | `64*8` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `ASSERT_ON`

定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| 定義了 `ASSERT_ON` | `assert_input_axis`（axis_checker） | [L200–L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L200-L225) |

設定值：

- `ASSERT_ON`：各板級都未定義

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只有宣告、assign 或 always 的分支：

- 定義了 `SIMULATION`：[L208–L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L208-L210)

設定值：

- `SIMULATION`：各板級都未定義

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`ptp_top`](README.md) | [`u_ptp_ingress`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_top.sv#L297) | `AXI_DWIDTH = AXI_DWIDTH`、`KEEP_WIDTH = KEEP_WIDTH`、`HIF_CLK_FREQ = HIF_CLK_FREQ`、`PTP_CLK_FREQ = PTP_CLK_FREQ`、`PTP_INGRESS_WIDTH = PTP_INGRESS_WIDTH` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `ptp_axis_drop` | [`axis_drop`](../lib/axis_drop.md) |  | [L92](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L92-L96) |
| `u_axis_buffer` | [`axis_buffer`](../lib/axis_buffer.md) |  | [L113](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L113-L119) |
| `ptp_axis_reg` | [`axis_reg`](../lib/axis_reg.md) |  | [L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L142-L145) |
| `axis_to_ptp` | [`axis_to_vec`](../lib/axis_to_vec.md) |  | [L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L156-L159) |
| `assert_input_axis` | [`axis_checker`](../lib/axis_checker.md) | `ifdef ASSERT_ON`；assertion，不畫 | [L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L201-L213) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_to_ptp` | `本層邏輯` | axis_busy_*<br/>＋ptp_ingress_data | `axis_busy`、`ptp_ingress_data` |
| `u_axis_buffer` | `ptp_axis_reg` | cdc_axis_* | `cdc_axis_tdata`、`cdc_axis_tkeep`、`cdc_axis_tlast`、`cdc_axis_tuser`、`cdc_axis_tvalid` |
| `ptp_axis_drop` | `u_axis_buffer` | drp_axis_* | `drp_axis_tdata`、`drp_axis_tkeep`、`drp_axis_tlast`、`drp_axis_tuser`、`drp_axis_tvalid` |
| `i_axis_*（輸入）` | `ptp_axis_drop` | inp_axis_* | `inp_axis_tdata`、`inp_axis_tkeep`、`inp_axis_tlast`、`inp_axis_tuser`、`inp_axis_tvalid` |
| `ptp_axis_reg` | `axis_to_ptp` | ptp_axis_reg_* | `ptp_axis_reg_tdata`、`ptp_axis_reg_tkeep`、`ptp_axis_reg_tlast`、`ptp_axis_reg_tvalid` |
| `ptp_axis_reg` | `本層邏輯` | ptp_axis_reg_* | `ptp_axis_reg_tuser` |
| `axis_to_ptp` | `其他（輸出）` | o_ptp_ingress_vld | `o_ptp_ingress_vld` |
| `本層邏輯` | `o_inp_axis_*（輸出）` | o_inp_axis_* | `o_inp_axis_tuser` |
| `本層邏輯` | `其他（輸出）` | o_ptp_ingress_data | `o_ptp_ingress_data` |
| `本層邏輯` | `axis_to_ptp` | ptp_done | `ptp_done` |

</details>

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_hif_clk` | 輸入 | 1 |
| `i_hif_rst` | 輸入 | 1 |
| `i_axis_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_tkeep` | 輸入 | `[KEEP_WIDTH-1:0]` |
| `i_axis_tvalid` | 輸入 | 1 |
| `i_axis_tuser` | 輸入 | `[W_USER-1:0]` |
| `i_axis_tlast` | 輸入 | 1 |
| `o_axis_tready` | 輸出 | 1 |
| `o_inp_axis_tuser` | 輸出 | `[W_USER-1:0]` |
| `o_ptp_ingress_data` | 輸出 | `[7:0]` |
| `o_ptp_ingress_vld` | 輸出 | 1 |

## 被誰使用

- [`ptp_top`](README.md)：`u_ptp_ingress`
