[data_sync.sv#L18–L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L18-L62)：每個 bit 一條 `SYNC_DEPTH`（預設 2）級的移位暫存器，加上 `ASYNC_REG`、`DONT_TOUCH`、`syn_preserve` 等屬性，讓合成工具把同步鏈放在一起、不做最佳化。`RST_SYNC = "TRUE"` 用同步 reset，否則非同步 reset。

**使用條件**：每個 bit 各自同步，多 bit 匯流排在變化的瞬間，目的端可能看到新舊混合的值。只有以下情況安全：單 bit；各 bit 意義獨立；Gray code；或資料在另一個已同步的控制訊號之前就固定（「資料先固定、控制後同步」）。
