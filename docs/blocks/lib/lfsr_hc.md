# `lfsr_hc`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › **`lfsr_hc`**（`eth_crc_inst`）

## 功能綜觀

並行 CRC / LFSR 計算：每拍處理 `DATA_WIDTH` 位元，依目前狀態與輸入資料以展開的 XOR 方程式算出下一個狀態。

原始碼：[`fpga/nv_hsb_ip/roce/lfsr_hc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv)（426 行）。分類：測試・資料產生。

## 方塊圖

[![lfsr_hc block view](lfsr_hc.svg)](lfsr_hc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 內部運作

### `lfsr_hc`

由 `gen_lfsr.py` 產生的平行 CRC-32（多項式 `0x04C11DB7`）。模組邊界把狀態與資料的位元順序反轉（[lfsr_hc.sv#L416–L423](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L416-L423)）。

只產生了 `DATA_WIDTH` = 8、16、32、64、128、256、288、416、512、544、1024 的方程式；**其他寬度直接輸出輸入狀態（CRC 不變）**（[lfsr_hc.sv#L408–L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L408-L411)）。`roce_icrc` 會為每個 byte 數各實例化一個 `lfsr_hc`（64-bit 時 8、16、…、64），其中沒有方程式的寬度（例如 24、40）就是空殼。但上表需要的寬度（64-bit：32、64；512-bit：32、288、416、512）都有方程式：288 = 36 byte、416 = 52 byte 就是為 32 byte frame 與 ACK 準備的。

`dp_pkt` 的 frame CRC 也用 `lfsr_hc`（`DATA_WIDTH = W_DATA`，整拍計算）。

32 bit CRC 的平行計算（純組合邏輯）：輸入目前的 32 bit 狀態 `state_in` 與一拍資料 `data_in`（寬度 `DATA_WIDTH`），輸出處理完這一拍之後的狀態 `state_out`，整拍展開成 XOR 樹，一拍算完。`dp_pkt` 的 `frame_crc_inst` 以整個資料寬度（`W_DATA`）用它，每個資料 beat 前進一次，累積整個 frame 的 CRC（起始值與跨封包接力見 dp_pkt_top 的 CRC RAM）。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `DATA_WIDTH`

依 `DATA_WIDTH`（8 / 16 / 32 / 64）選擇一組展開後的 XOR 方程式計算 `lfsr_c`，每拍處理 `DATA_WIDTH` 位元；只有列出的寬度有實作。

只有宣告、assign 或 always 的分支：

- `DATA_WIDTH==8`：[L35–L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L35-L68)
- `DATA_WIDTH==16`：[L69–L102](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L69-L102)
- `DATA_WIDTH==32`：[L103–L136](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L103-L136)
- `DATA_WIDTH==64`：[L137–L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L137-L170)
- `DATA_WIDTH==128`：[L171–L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L171-L204)
- `DATA_WIDTH==256`：[L205–L238](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L205-L238)
- `DATA_WIDTH==288`：[L239–L272](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L239-L272)
- `DATA_WIDTH==416`：[L273–L306](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L273-L306)
- `DATA_WIDTH==512`：[L307–L340](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L307-L340)
- `DATA_WIDTH==544`：[L341–L374](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L341-L374)
- `DATA_WIDTH==1024`：[L375–L408](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L375-L408)
- 以上條件都不成立（`else`）：[L409–L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L409-L411)

設定值：

- `DATA_WIDTH` 預設 `8`
- `dp_pkt` 的 `frame_crc_inst` 傳入 `W_DATA`
- `roce_icrc` 的 `eth_crc_inst` 傳入 `W_DATA/W_KEEP*(i+1)`

## 參考

<details markdown="1"><summary>參數（1）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DATA_WIDTH` | `8` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`dp_pkt`](../dp_pkt_top/dp_pkt.md) | [`frame_crc_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L220) | `DATA_WIDTH = W_DATA` |
| [`roce_icrc`](roce_icrc.md) | [`eth_crc_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L191) | `DATA_WIDTH = W_DATA/W_KEEP*(i+1)` |

</details>

<details markdown="1"><summary>埠（3）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `data_in` | 輸入 | `[DATA_WIDTH-1:0]` |
| `state_in` | 輸入 | `[31:0]` |
| `state_out` | 輸出 | `[31:0]` |

</details>

被誰使用：[`dp_pkt`](../dp_pkt_top/dp_pkt.md)（`frame_crc_inst`）；[`roce_icrc`](roce_icrc.md)（`eth_crc_inst`）
