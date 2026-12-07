# `lfsr_hc`

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › **`lfsr_hc`**（`eth_crc_inst`）

## 功能綜觀

**並行 CRC / LFSR 計算：每拍處理 `DATA_WIDTH` 位元，依目前狀態與輸入資料以展開的 XOR 方程式算出下一個狀態。**

## 方塊圖

[![lfsr_hc block view](lfsr_hc.svg)](lfsr_hc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

**由 `gen_lfsr.py` 產生的平行 CRC-32（多項式 `0x04C11DB7`）。** 模組邊界把狀態與資料的位元順序反轉。

只產生了 `DATA_WIDTH` = 8、16、32、64、128、256、288、416、512、544、1024 的方程式；**其他寬度直接輸出輸入狀態（CRC 不變）**。`roce_icrc` 會為每個 byte 數各實例化一個 `lfsr_hc`（64-bit 時 8、16、…、64），其中沒有方程式的寬度（例如 24、40）就是空殼。但上表需要的寬度（64-bit：32、64；512-bit：32、288、416、512）都有方程式：288 = 36 byte、416 = 52 byte 就是為 32 byte frame 與 ACK 準備的。

`dp_pkt` 的 frame CRC 也用 `lfsr_hc`（`DATA_WIDTH = W_DATA`，整拍計算）。

**32 bit CRC 的平行計算（純組合邏輯）**：輸入目前的 32 bit 狀態 `state_in` 與一拍資料 `data_in`（寬度 `DATA_WIDTH`），輸出處理完這一拍之後的狀態 `state_out`，整拍展開成 XOR 樹，一拍算完。`dp_pkt` 的 `frame_crc_inst` 以整個資料寬度（`W_DATA`）用它，每個資料 beat 前進一次，累積整個 frame 的 CRC（起始值與跨封包接力見 dp_pkt_top 的 CRC RAM）。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>1 組條件：DATA_WIDTH</summary>

### `DATA_WIDTH`

依 `DATA_WIDTH`（8 / 16 / 32 / 64）選擇一組展開後的 XOR 方程式計算 `lfsr_c`，每拍處理 `DATA_WIDTH` 位元；只有列出的寬度有實作。

**只改變本模組自己邏輯的條件**：`DATA_WIDTH==8`、`DATA_WIDTH==16`、`DATA_WIDTH==32`、`DATA_WIDTH==64`、`DATA_WIDTH==128`、`DATA_WIDTH==256`、`DATA_WIDTH==288`、`DATA_WIDTH==416`、`DATA_WIDTH==512`、`DATA_WIDTH==544`、`DATA_WIDTH==1024`、以上條件都不成立（`else`）。

設定值：

- `DATA_WIDTH` 預設 `8`
- `dp_pkt` 的 `frame_crc_inst` 傳入 `W_DATA`
- `roce_icrc` 的 `eth_crc_inst` 傳入 `W_DATA/W_KEEP*(i+1)`

</details>

## 相關

被誰使用：[`dp_pkt`](../dp_pkt_top/dp_pkt.md)（`frame_crc_inst`）；[`roce_icrc`](roce_icrc.md)（`eth_crc_inst`）
