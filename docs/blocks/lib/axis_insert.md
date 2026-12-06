# `axis_insert`

位置：[`HOLOLINK_top`](../README.md) › [`eth_pkt`](../eth_pkt/README.md) › **`axis_insert`**（`u_vlan_add`）

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_insert.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv)（325 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![axis_insert block view](axis_insert.svg)](axis_insert.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](axis_insert-logic.md) | 在封包的固定位置（`BIT_OFFSET`）插入 `i_insert_data`。 |

## 說明

### `axis_insert`

[`axis_insert.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv)（逐行）：在封包的第 `INSERT_OFFSET` bit 插入 `INSERT_WIDTH` bit，之後的資料整體往後移。`eth_pkt` 用 `INSERT_OFFSET = 96`、`INSERT_WIDTH = 32`：在兩個 MAC 位址之後插入 4 byte VLAN tag。

合成時依參數算出插入點落在哪一拍、哪個位置，選用不同的狀態路徑（[L44–L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L44-L71)）：

| HIF 寬度 | 插入點 | 狀態路徑 | 說明 |
|---|---|---|---|
| 64 bit | 第 2 拍 bit 32（`D_CYCLES = 2`，剛好填滿到拍尾：`EVEN_FILL`） | `S_DATA → S_DATA_INSERT → S_REG_DATA …` | 第 2 拍輸出 `{VLAN, 原資料[31:0]}`，之後每拍輸出 `{本拍[31:0], 上一拍[63:32]}` |
| 512 bit | 第 1 拍 bit 96，插入後仍在同一拍內（`ENCAPSULATED`） | `S_DATA_INSERT_DATA → S_REG_DATA …` | 第 1 拍輸出 `{原資料[479:96], VLAN, 原資料[95:0]}`，之後每拍錯位 32 bit |

- **逐封包啟用**：`i_enable` 在封包第一拍時鎖進 `pkt_enable`，整個封包期間不變；未啟用時資料直接通過（[L92–L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L92-L106)、[L305](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L305)）。
- **最後一拍**：`tkeep_final = TKEEP_ADD | (tkeep << 4 byte)`；原本最後一拍若有超過 `W_KEEP − 4` byte 有效，錯位後放不下，需要多送一拍（`extra_cycle`，`S_REG_PAD`），這一拍對輸入拉低 `tready`（[L299–L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L299-L322)）。
- 所以 VLAN 插入每個封包最多只多 1 拍，不會在封包中間產生空檔。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `AXI_DWIDTH` | `64` |  |
| `INSERT_OFFSET` | `16` |  |
| `INSERT_WIDTH` | `32` |  |

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `OFFSET_NEXT_CYCLE`

相關 localparam（與 `axis_remove` 對稱）：`INSERT_IS_EVEN_START`（`BIT_OFFSET == 0`）、`INSERT_IS_EVEN_FILL`（插入後結束於拍邊界）、`INSERT_IS_ENCAPSULATED`（插入欄位在一拍內且不從 bit 0 開始）、`INSERT_IS_MULTI_CYCLE`（跨多拍）、`OFFSET_NEXT_CYCLE`（插入後原資料往下一拍錯位的位元數）。

本組：`OFFSET_NEXT_CYCLE == 0` 時插入後資料不錯位，`d_reg_data` 直接用前一拍；否則為 `{輸入低 OFFSET_NEXT_CYCLE 位, 前一拍高位}`。

只有宣告、assign 或 always 的分支：

- `OFFSET_NEXT_CYCLE == 0`：[L152–L154](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L152-L154)
- 以上條件都不成立（`else`）：[L154–L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L154-L156)

### `INSERT_IS_EVEN_FILL` / `INSERT_IS_EVEN_START` / `INSERT_IS_MULTI_CYCLE`

決定插入開始拍與整拍插入：不從 bit 0 開始且（結束於拍邊界或跨多拍）時 `d_data_insert = {插入資料低位, 原資料 BIT_OFFSET 以下}`；跨多拍或（從 bit 0 開始且結束於拍邊界）時 `d_insert_full` 逐拍取插入資料的整拍；跨多拍且兩端都不對齊時 `d_insert_last` 為 `{輸入低位, 插入資料最後一段}`。其他情況為原資料。

只有宣告、assign 或 always 的分支：

- `(INSERT_IS_EVEN_FILL || (INSERT_IS_MULTI_CYCLE && !INSERT_IS_EVEN_START)) && !INSERT_IS_EVEN_START`：[L159–L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L159-L161)
- 以上條件都不成立（`else`）：[L161–L163](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L161-L163)、[L173–L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L173-L175)、[L179–L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L179-L181)
- `INSERT_IS_MULTI_CYCLE || (INSERT_IS_EVEN_FILL && INSERT_IS_EVEN_START)`：[L171–L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L171-L173)
- `INSERT_IS_MULTI_CYCLE && !INSERT_IS_EVEN_START && !INSERT_IS_EVEN_FILL`：[L177–L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L177-L179)

### `INSERT_IS_EVEN_START`

插入從 bit 0 開始時，`d_insert_data = {輸入低 LAST_BITS 位, 插入資料最高 LAST_BITS 位}`；否則為原資料。

只有宣告、assign 或 always 的分支：

- `INSERT_IS_EVEN_START`：[L165–L167](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L165-L167)
- 以上條件都不成立（`else`）：[L167–L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L167-L169)

### `INSERT_IS_ENCAPSULATED` / `INSERT_IS_MULTI_CYCLE`

插入欄位在一拍內且不跨拍時，該拍為 `{原資料高位, 插入資料, 原資料 BIT_OFFSET 以下}`；其他情況為原資料。

只有宣告、assign 或 always 的分支：

- `!INSERT_IS_MULTI_CYCLE && INSERT_IS_ENCAPSULATED`：[L183–L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L183-L185)
- 以上條件都不成立（`else`）：[L185–L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L185-L187)

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`eth_pkt`](../eth_pkt/README.md) | [`u_vlan_add`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L262) | `AXI_DWIDTH = W_DATA`、`INSERT_OFFSET = 96`、`INSERT_WIDTH = 32` |

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `i_insert_data` | 輸入 | `[INSERT_WIDTH-1:0]` |
| `i_enable` | 輸入 | 1 |
| `i_axis_rx_tvalid` | 輸入 | 1 |
| `i_axis_rx_tdata` | 輸入 | `[AXI_DWIDTH-1:0]` |
| `i_axis_rx_tlast` | 輸入 | 1 |
| `i_axis_rx_tuser` | 輸入 | 1 |
| `i_axis_rx_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `o_axis_rx_tready` | 輸出 | 1 |
| `o_axis_tx_tvalid` | 輸出 | 1 |
| `o_axis_tx_tdata` | 輸出 | `[AXI_DWIDTH-1:0]` |
| `o_axis_tx_tlast` | 輸出 | 1 |
| `o_axis_tx_tuser` | 輸出 | 1 |
| `o_axis_tx_tkeep` | 輸出 | `[W_KEEP-1:0]` |
| `i_axis_tx_tready` | 輸入 | 1 |

## 被誰使用

- [`eth_pkt`](../eth_pkt/README.md)：`u_vlan_add`
