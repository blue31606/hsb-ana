### `eeprom_info`

用 `m_apb[2]` 直接操作 I2C 控制器的暫存器（`0x0300_02xx`），從 I2C 裝置 0x50 讀出 EEPROM 前 256 byte（[eeprom_info.sv#L118–L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L118-L256)）。

**啟動**：`sys_init` 完成（`i_init`）後再等 32 個 APB 時脈。

**每一輪（共 8 輪，每輪 32 byte）的 APB 序列**：

| `reg_seq` | 位址 | 寫入值 | 用途 |
|---|---|---|---|
| 0 | `0x0300_0200` | 0 | 清除 start |
| 1 | `0x0300_020C` | `CLK_DIV_CNT` | SCL 分頻：`⌈f_APB / 400 kHz / 2⌉`，19.53 MHz 時為 25（390 kHz） |
| 2 | `0x0300_0208` | `{16'h0020, 寫入 byte 數}` | 讀 32 byte |
| 3 | `0x0300_0210` | `0x004C_4B40` | 逾時 5,000,000 個 APB 時脈 |
| 4 | `0x0300_0300` | EEPROM 內部位址 | `EEPROM_REG_ADDR_BITS = 16` 時寫 2 byte |
| 5 | `0x0300_0200` | `0x0050_0001` | 裝置 0x50、start |
| 6 | `0x0300_0280`（讀） | | `status[0]` busy 時重讀 |
| 7–14 | `0x0300_0300`–`0x0300_031C`（讀） | | 讀回 8 個 word，每個 word 拆 4 byte 處理 |

每次 APB 存取之間固定等 32 拍。

**欄位擷取**（[eeprom_info.sv#L325–L425](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L325-L425)）：讀到特定 word 時直接從 `prdata` 取出：

| EEPROM byte | 欄位 | 預設值（reset 值） |
|---|---|---|
| 20–39 | board 版本（20 byte） | 0 |
| 60–63 | IP 位址 | 0 |
| 64 | `0x17` 表示 IP 有效 | |
| 68–73 | MAC 位址 | `CA:FE:C0:FF:EE:00` |
| 74–80 | board SN（56 bit） | `0x56341278563412` |

**CRC**（[eeprom_info.sv#L276–L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L276-L322)）：

- 程式實際用 `0x8C` 右移，也就是反射多項式 `0x31`（x⁸ + x⁵ + x⁴ + 1，Dallas / Maxim CRC-8），初值 0。
- 計算範圍是 byte 0–254，`eeprom_crc_err = (CRC ≠ 0)`。
- `eeprom_crc_err` 在 `HOLOLINK_top` 中**沒有連到任何地方**，CRC 結果不影響開機，欄位不論 CRC 是否正確都會被使用。

沒有定義 `ENUM_EEPROM` 時不實例化，改由板級從 `i_mac_addr`、`i_board_sn`、`i_enum_vld` 提供。
