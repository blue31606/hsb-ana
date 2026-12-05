### `axis_insert`

[`axis_insert.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv)（逐行）：在封包的第 `INSERT_OFFSET` bit 插入 `INSERT_WIDTH` bit，之後的資料整體往後移。`eth_pkt` 用 `INSERT_OFFSET = 96`、`INSERT_WIDTH = 32`：在兩個 MAC 位址之後插入 4 byte VLAN tag。

合成時依參數算出插入點落在哪一拍、哪個位置，選用不同的狀態路徑（[L44–L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L44-L71)）：

| HIF 寬度 | 插入點 | 狀態路徑 | 說明 |
|---|---|---|---|
| 64 bit | 第 2 拍 bit 32（`D_CYCLES = 2`，剛好填滿到拍尾：`EVEN_FILL`） | `S_DATA → S_DATA_INSERT → S_REG_DATA …` | 第 2 拍輸出 `{VLAN, 原資料[31:0]}`，之後每拍輸出 `{本拍[31:0], 上一拍[63:32]}` |
| 512 bit | 第 1 拍 bit 96，插入後仍在同一拍內（`ENCAPSULATED`） | `S_DATA_INSERT_DATA → S_REG_DATA …` | 第 1 拍輸出 `{原資料[479:96], VLAN, 原資料[95:0]}`，之後每拍錯位 32 bit |

- **逐封包啟用**：`i_enable` 在封包第一拍時鎖進 `pkt_enable`，整個封包期間不變；未啟用時資料直接通過（[L92–L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L92-L106)、[L305](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L305)）。
- **最後一拍**：`tkeep_final = TKEEP_ADD | (tkeep << 4 byte)`；原本最後一拍若有超過 `W_KEEP − 4` byte 有效，錯位後放不下，需要多送一拍（`extra_cycle`，`S_REG_PAD`），這一拍對輸入拉低 `tready`（[L299–L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_insert.sv#L299-L322)）。
- 所以 VLAN 插入每個封包最多只多 1 拍，不會在封包中間產生空檔。
