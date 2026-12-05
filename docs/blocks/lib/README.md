# 共用元件

`lib_axis/`、`lib_apb/`、`misc/` 底下、本身還有子 instance 的元件，以及被兩個以上頂層模組用到的模組（例如 `roce_icrc`）。只有葉節點的元件不另外建頁。

| Module | 原始碼 |
|---|---|
| [`s_apb_reg`](s_apb_reg.md) | [`fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv) |
| [`s_apb_ram`](s_apb_ram.md) | [`fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_ram.sv) |
| [`roce_icrc`](roce_icrc.md) | [`fpga/nv_hsb_ip/roce/roce_icrc.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv) |
| [`axis_buffer`](axis_buffer.md) | [`fpga/nv_hsb_ip/lib_axis/axis_buffer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_buffer.sv) |
| [`dc_fifo_stub`](dc_fifo_stub.md) | [`fpga/nv_hsb_ip/misc/dc_fifo_stub.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv) |
| [`dc_fifo_generic`](dc_fifo_generic.md) | [`fpga/nv_hsb_ip/misc/dc_fifo_generic.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv) |
| [`cdc_reset_handshake`](cdc_reset_handshake.md) | [`fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv) |
| [`axis_remove`](axis_remove.md) | [`fpga/nv_hsb_ip/lib_axis/axis_remove.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv) |
| [`axis_arb`](axis_arb.md) | [`fpga/nv_hsb_ip/lib_axis/axis_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv) |
| [`pulse_sync`](pulse_sync.md) | [`fpga/nv_hsb_ip/misc/pulse_sync.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv) |
| [`axis_hdr`](axis_hdr.md) | [`fpga/nv_hsb_ip/lib_axis/axis_hdr.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_hdr.sv) |
| [`moving_avg`](moving_avg.md) | [`fpga/nv_hsb_ip/misc/moving_avg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/moving_avg.sv) |
| [`axis_reg`](axis_reg.md) | [`fpga/nv_hsb_ip/lib_axis/axis_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv) |
| [`rrarb`](rrarb.md) | [`fpga/nv_hsb_ip/misc/rrarb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv) |
| [`priority_arb`](priority_arb.md) | [`fpga/nv_hsb_ip/misc/priority_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv) |
