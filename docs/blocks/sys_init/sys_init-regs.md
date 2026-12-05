# `sys_init`：暫存器

位置：[`HOLOLINK_top`](../README.md) › [`sys_init`](README.md) › **暫存器**

[![暫存器](sys_init-regs.svg)](sys_init-regs.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## `u_reg_init`（m_apb_reg）

[原始碼 L74](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L74)。參數：`N_REG = N_REG`（= 1）、`N_DELAY = 32`。

使用端的接線：

| 埠 | 接到 |
|---|---|
| `i_data` | `init_data` |
| `i_addr` | `init_addr` |
| `i_init` | `init_en` |
| `i_init_en` | `1'b1` |
| `i_wren` | `{N_REG{1'b1}}` |
| `o_done` | `init_done` |
| `o_ready` | `` |
| `o_data` | `` |
| `o_addr` | `` |
| `o_err` | `init_err` |
