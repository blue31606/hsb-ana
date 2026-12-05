# `dp_pkt_top`：CRC RAM（crc_ram）

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **CRC RAM（crc_ram）**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：frame CRC 中間值

每個 VP 一筆 32 bit 的 **frame CRC 中間值**（`crc_ram[N_INPT]`，[L332–L353](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L332-L353)）。CRC 涵蓋整個 frame 的 payload，但 frame 被切成很多個封包、而且不同 VP 的封包交錯送出，所以每個 VP 的進度要存起來。流程：header FSM 啟動一個封包時，`dp_pkt` 以 `crc_idx`（這個 VP）讀出存著的 CRC 當起始值——新 frame 時改用全 1（`crc_in = is_new ? '1 : crc_ram_data`，[L1041](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1041)）；封包送完時 `dp_pkt` 回報 `crc_valid`，把算到這一包為止的 CRC（`crc_out`）寫回同一格（[L816](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L816)、[L920](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L920)）。frame 最後送 metadata 時讀出最終值，與暫存器 `dp_pkt_crc_xor` 做 XOR 成 `frame_crc`（[L1015](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1015)），放進 metadata 讓 host 檢查資料完整。

[![CRC RAM（crc_ram）](dp_pkt_top-crcram.svg)](dp_pkt_top-crcram.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## CRC RAM 每筆欄位與存取時機

| 項目 | 內容 |
|---|---|
| 欄位 | [31:0] 這個 VP 目前 frame 的 CRC 中間值 |
| 讀 | header FSM 不在 IDLE 時，位址 = crc_idx（啟動中的 VP） |
| 使用 | 新 frame：起始值全 1；否則用讀出值接續計算 |
| 寫 | dp_pkt 送完一包（crc_valid）時寫回 crc_out |
| frame 結束 | 讀出值 XOR dp_pkt_crc_xor → frame_crc，放進 metadata |

## 與其他邏輯的關係

| 對象 | 關係 |
|---|---|
| [header FSM（roce_state）](dp_pkt_top-fsm.md) | 讀／回寫 |
