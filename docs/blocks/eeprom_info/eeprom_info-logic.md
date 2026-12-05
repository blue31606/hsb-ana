# `eeprom_info`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`eeprom_info`](README.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](eeprom_info-logic.svg)](eeprom_info-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `其他（輸出埠）` | `board_sn`、`board_version`、`eeprom_crc_err`、`ip_addr`、`ip_addr_vld`、`mac_addr` |
| → | `APB（輸出埠）` | `o_apb_m2s` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv)）：

```systemverilog
L264  assign o_apb_m2s = (state != SEQ_DONE) ? eth_apb_m2s : sys_apb_m2s;

L322  assign eeprom_crc_err = (|eeprom_crc);

L328  always_ff @(posedge i_aclk) begin
L329    if (i_arst) begin
L330      board_version <= 160'h00000000_00000000_00000000_00000000_00000000;
L331    end
L332    else if ((byte_cntr[7:5] == 3'h0) && (byte_cntr[4:2] == 3'h5) && penable && i_apb_s2m.pready) begin
L333      board_version[159:152] <= i_apb_s2m.prdata[7:0];
L334      board_version[151:144] <= i_apb_s2m.prdata[15:8];
L335      board_version[143:136] <= i_apb_s2m.prdata[23:16];
L336      board_version[135:128] <= i_apb_s2m.prdata[31:24];
L337    end
L338    else if ((byte_cntr[7:5] == 3'h0) && (byte_cntr[4:2] == 3'h6) && penable && i_apb_s2m.pready) begin
L339      board_version[127:120] <= i_apb_s2m.prdata[7:0];
L340      board_version[119:112] <= i_apb_s2m.prdata[15:8];
L341      board_version[111:104] <= i_apb_s2m.prdata[23:16];
L342      board_version[103:96]  <= i_apb_s2m.prdata[31:24];
L343    end
L344    else if ((byte_cntr[7:5] == 3'h0) && (byte_cntr[4:2] == 3'h7) && penable && i_apb_s2m.pready) begin
L345      board_version[95:88]   <= i_apb_s2m.prdata[7:0];
L346      board_version[87:80]   <= i_apb_s2m.prdata[15:8];
L347      board_version[79:72]   <= i_apb_s2m.prdata[23:16];
L348      board_version[71:64]   <= i_apb_s2m.prdata[31:24];
L349    end
L350    else if ((byte_cntr[7:5] == 3'h1) && (byte_cntr[4:2] == 3'h0) && penable && i_apb_s2m.pready) begin
L351      board_version[63:56]   <= i_apb_s2m.prdata[7:0];
L352      board_version[55:48]   <= i_apb_s2m.prdata[15:8];
L353      board_version[47:40]   <= i_apb_s2m.prdata[23:16];
L354      board_version[39:32]   <= i_apb_s2m.prdata[31:24];
L355    end
L356    else if ((byte_cntr[7:5] == 3'h1) && (byte_cntr[4:2] == 3'h1) && penable && i_apb_s2m.pready) begin
L357      board_version[31:24]   <= i_apb_s2m.prdata[7:0];
L358      board_version[23:16]   <= i_apb_s2m.prdata[15:8];
L359      board_version[15:8]    <= i_apb_s2m.prdata[23:16];
L360      board_version[7:0]     <= i_apb_s2m.prdata[31:24];
L361    end
L362  end

L368  always_ff @(posedge i_aclk) begin
L369    if (i_arst) begin
L370      ip_addr     <= 32'h00000000;
L371      ip_addr_vld <= 1'b0;
L372    end
L373    else if ((byte_cntr[7:5] == 3'h1) && (byte_cntr[4:2] == 3'h7) && penable && i_apb_s2m.pready) begin
L374      ip_addr[31:24] <= i_apb_s2m.prdata[7:0];
L375      ip_addr[23:16] <= i_apb_s2m.prdata[15:8];
L376      ip_addr[15:8]  <= i_apb_s2m.prdata[23:16];
L377      ip_addr[7:0]   <= i_apb_s2m.prdata[31:24];
L378    end
L379    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h0) && penable && i_apb_s2m.pready) begin
L380      ip_addr_vld <= i_apb_s2m.prdata[7:0] == 8'h17;
L381    end
L382  end

L388  always_ff @(posedge i_aclk) begin
L389    if (i_arst) begin
L390      mac_addr <= 48'hCAFEC0FFEE00;
L391    end
L392    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h1) && penable && i_apb_s2m.pready) begin
L393      mac_addr[47:40] <= i_apb_s2m.prdata[7:0];
L394      mac_addr[39:32] <= i_apb_s2m.prdata[15:8];
L395      mac_addr[31:24] <= i_apb_s2m.prdata[23:16];
L396      mac_addr[23:16] <= i_apb_s2m.prdata[31:24];
L397    end
L398    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h2) && penable && i_apb_s2m.pready) begin
L399      mac_addr[15:8] <= i_apb_s2m.prdata[7:0];
L400      mac_addr[7:0]  <= i_apb_s2m.prdata[15:8];
L401    end
L402  end

L408  always_ff @(posedge i_aclk) begin
L409    if (i_arst) begin
L410      board_sn <= 56'h563412_78563412;
L411    end
L412    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h2) && penable && i_apb_s2m.pready) begin
L413      board_sn[55:48] <= i_apb_s2m.prdata[23:16];
L414      board_sn[47:40] <= i_apb_s2m.prdata[31:24];
L415    end
L416    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h3) && penable && i_apb_s2m.pready) begin
L417      board_sn[39:32] <= i_apb_s2m.prdata[7:0];
L418      board_sn[31:24] <= i_apb_s2m.prdata[15:8];
L419      board_sn[23:16] <= i_apb_s2m.prdata[23:16];
L420      board_sn[15:8]  <= i_apb_s2m.prdata[31:24];
L421    end
L422    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h4) && penable && i_apb_s2m.pready) begin
L423      board_sn[7:0] <= i_apb_s2m.prdata[7:0];
L424    end
L425  end
```

行號連結：[L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L264-L264)、[L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L322-L322)、[L328](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L328-L362)、[L368](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L368-L382)、[L388](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L388-L402)、[L408](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L408-L425)
