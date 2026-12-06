# `sys_init`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`sys_init`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`sys_init`](README.md)。

## 概要

開機初始化的觸發與完成旗標：`i_init` 的上升沿產生 `init_en`（一旦拉起就保持），啟動 `u_reg_init`（m_apb_reg）依序寫入初始暫存器表；`u_reg_init` 回報 `init_done` 後，`o_done` 被設起並保持到 reset。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_init` |
| ← | `u_reg_init` | `init_done`、`init_err` |
| → | `u_reg_init` | `init_en` |
| → | `其他（輸出埠）` | `o_done` |

### 原始碼

**宣告**

```systemverilog
L41   logic       init_q;
L42   logic       init_en;
L57   logic [W_DATA-1:0] init_data [N_REG];
L58   logic [W_ADDR-1:0] init_addr [N_REG];
L68   logic              init_err;
L69   logic              init_done;
L94   logic done;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv)）

```systemverilog
L44   always_ff @(posedge i_aclk) begin
L45     if (i_arst) begin
L46       init_q     <= 1'b0;
L47       init_en    <= 1'b0;
L48     end
L49     else begin
L50       init_q     <= i_init;
L51       if (!init_en) begin
L52         init_en    <= i_init & !init_q;
L53       end
L54     end
L55   end

L63       assign init_addr [i] = i_init_reg [i][W_ADDR+W_DATA-1:W_DATA];

L64       assign init_data [i] = i_init_reg [i][       W_DATA-1:     0];

L96   always_ff @(posedge i_aclk) begin
L97     if (i_arst) begin
L98       done <= 0;
L99     end
L100    else begin
L101      done <= done | init_done;
L102    end
L103  end

L105  assign o_done = done;
```

行號連結：[L44](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L44-L55)、[L63](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L63-L63)、[L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L64-L64)、[L96](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L96-L103)、[L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L105-L105)

</details>
