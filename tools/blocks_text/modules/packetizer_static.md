| 項目 | 說明 | 原始碼 |
|---|---|---|
| 可用 pattern | `PATTERN_MASK & FIXED_PATTERN_ALL_MASK` | [L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L57) |
| 歷史深度 | 所有啟用 pattern 中最大的 `NUM_CYCLES`（合成時計算） | [L66–L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L66-L86) |
| 排程 | `IDLE` 時依 `pack_scratch[5:0]` 查表取得 `ld_arr` / `max_addr` / `latency`，進入其他狀態後鎖住直到這筆交易結束；不支援的 ID 用「每列都讀」的排程（等同 bypass） | [L269–L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L269-L312)、[L108–L115](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L108-L115) |
| 路由 | 每個 pattern、每列、每個輸出 bit 都是合成時決定的接線；執行時只剩「依列號選列」與「依 ID 選 pattern」兩級多工器，再打一拍 | [L164–L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L164-L209) |
| VP | 只寫 VP 0；`duplicate` 時複製到所有 VP；VP 寬度 = `DIN_WIDTH` | [L213–L250](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L213-L250) |

列號與資料的相位：`pattern_cycle` 延遲 2 拍（`pattern_cycle_pipe[1]`），和可程式化路徑中 SORT RAM 讀取的相位一致（[L95–L97](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L95-L97)）。
