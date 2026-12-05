# `dp_pkt_top`：狀態 RAM（sts_ram）

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **狀態 RAM（sts_ram）**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：psn・buf_ptr・vaddr・frame_num

每個 VP 一筆、89 bit 的**狀態 RAM**（分散式 RAM，`sts_ram[N_INPT]`，[L305–L330](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L305-L330)），記住這個 VP 送到哪裡了。header FSM 在 IDLE 選出 VP 後，下一拍以 VP 編號讀出（`sts_ram_rden`）；在 STORE 把算好的下一個狀態寫回（`sts_ram_wren`）。欄位見下表（讀出 `sts_ram_data` [L405–L413](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L405-L413)、寫回 `sts_ram_wrdata` [L415–L423](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L415-L423)）。幾個關鍵：`vaddr` 以 128 byte page 為單位，是這個 VP 下一包要寫進 host buffer 的位置；新 frame（bit 3 = 0）時 FSM 不用 `vaddr`，改從設定 RAM 算 buffer 起點；frame 結束送 metadata（imm 封包）時 `buf_ptr` 換到下一個 buffer、`frame_num` 加一。reset 清 0，所以每個 VP 的第一包一定是新 frame。

[![狀態 RAM（sts_ram）](dp_pkt_top-sts.svg)](dp_pkt_top-sts.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 狀態 RAM 每筆欄位（89 bit）

| 位元 | 名稱 | 讀出時的意義 | STORE 寫回的值 |
|---|---|---|---|
| `[0]` | 已執行過 | 0 = 這個 VP 第一次執行（is_first_run） | 1 |
| `[1]` | is_last | 下一包是 frame 的最後一包 | nxt_pkt_is_last |
| `[2]` | pkt_is_done | 上一個 frame 已送完 | (is_last && 非 imm) || 單包模式 |
| `[3]` | !is_new | 0 = 下一包是新 frame 的開始 | !pkt_is_imm（送完 metadata 後歸 0） |
| `[15:4]` | buf_ptr | 目前使用的 host buffer 編號 | imm 封包時換成 buf_ptr_nxt |
| `[16]` | line_end | 下一包結束在一個 line 的邊界 | nxt_pkt_le |
| `[40:17]` | psn | 下一包的 PSN | psn + 1（1722B 的 imm 封包歸 0） |
| `[72:41]` | vaddr | 下一包的寫入位置（page = 128 B） | roce_nxt_vaddr（本包位置 + 長度，進位到 page） |
| `[88:73]` | frame_num | frame 編號 | imm 封包時加一 |

## 與其他邏輯的關係

| 對象 | 關係 |
|---|---|
| [header FSM（roce_state）](dp_pkt_top-fsm.md) | 讀（LOAD_STS）／回寫（STORE） |
