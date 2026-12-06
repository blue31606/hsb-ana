[data_sync.sv#L18–L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L18-L62)：每個 bit 一條 `SYNC_DEPTH`（預設 2）級的移位暫存器，加上 `ASYNC_REG`、`DONT_TOUCH`、`syn_preserve` 等屬性，讓合成工具把同步鏈放在一起、不做最佳化。`RST_SYNC = "TRUE"` 用同步 reset，否則非同步 reset。

每個 bit 各自同步；多 bit 值在變化的那一拍，目的端各 bit 可能在不同拍更新。
