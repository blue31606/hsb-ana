### `lfsr_hc`

由 `gen_lfsr.py` 產生的平行 CRC-32（多項式 `0x04C11DB7`）。模組邊界把狀態與資料的位元順序反轉（[lfsr_hc.sv#L416–L423](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L416-L423)）。

只產生了 `DATA_WIDTH` = 8、16、32、64、128、256、288、416、512、544、1024 的方程式；**其他寬度直接輸出輸入狀態（CRC 不變）**（[lfsr_hc.sv#L408–L411](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/lfsr_hc.sv#L408-L411)）。`roce_icrc` 會為每個 byte 數各實例化一個 `lfsr_hc`（64-bit 時 8、16、…、64），其中沒有方程式的寬度（例如 24、40）就是空殼。但上表需要的寬度（64-bit：32、64；512-bit：32、288、416、512）都有方程式：288 = 36 byte、416 = 52 byte 就是為 32 byte frame 與 ACK 準備的。

`dp_pkt` 的 frame CRC 也用 `lfsr_hc`（`DATA_WIDTH = W_DATA`，整拍計算）。
