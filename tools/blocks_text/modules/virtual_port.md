`HOLOLINK_top` 使用 `DYNAMIC_VP = 0`：`ctrl = {select, commit}`，`commit && din_valid` 時把 `din[select × VP_SIZE +: VP_SIZE]` 寫進 FIFO（[L153–L170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L153-L170)）。`DYNAMIC_VP = 1` 的可變長度累積邏輯（[L60–L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L60-L147)）在 `HOLOLINK_top` 不會被合成。

FIFO 大小（[L24–L30](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L24-L30)）：

| 參數 | 公式 | `MTU = 4096`、64-bit | `MTU = 1500`、64-bit | `MTU = 4096`、512-bit |
|---|---|---|---|---|
| `AE_FLAG` | `(MTU − 79) / (DOUT_WIDTH/8) + 1` | 503 | 178 | 63 |
| 深度 | `2 × AE_FLAG` | 1006（約 8 KB） | 356（約 2.8 KB） | 126（約 8 KB） |
| 實體深度（`dc_fifo` 補到 2 的次方） | | 1024 | 512 | 128 |
| `AF_FLAG` | `((深度 + 1) / 8) × 7` | 875 | 308 | 105 |

`AE_FLAG` 約等於一個封包的 payload（MTU 扣掉 79 byte header 預留），所以 FIFO 能放約 2 個封包的資料，almost-full 在 7/8。FIFO 設定 `NO_BACKPRESSURE = 1`，不會對寫入端背壓，防止溢位完全依賴上游看 `almost_full` 停止讀取（`pack_tready`）。排序網路管線約 `PACK_PIPE_COUNT + 3` 拍，遠小於 1/8 深度的餘裕。

輸出閘控（[L243–L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L243-L256)）：`tvalid` 只在「FIFO 不是 almost empty」「下游 ready」「FIFO 中已有完整 frame 結尾（`tlast_buffered`）」三者之一成立時放行。效果是 `dp_pkt_top` 在一個封包內不會斷流，除非 frame 已經結束。

`o_axis_tkeep` 固定全 1、`o_axis_tuser` 固定 0（[L254–L255](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L254-L255)）：frame 最後一個輸出 word 若未填滿，多出的 byte 仍標成有效，長度由 `dp_pkt_top` 依設定計算。
