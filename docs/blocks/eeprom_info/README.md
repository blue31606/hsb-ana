# `eeprom_info`

位置：[`HOLOLINK_top`](../README.md) › **`eeprom_info`**（`u_eeprom_info`）

原始碼：[`fpga/nv_hsb_ip/sys_init/eeprom_info.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv)（430 行）。分類：控制・暫存器（APB）。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![eeprom_info block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](eeprom_info-logic.md) | 開機時透過 I2C 從板上 EEPROM 讀出板資訊。 |

## 說明

### `eeprom_info`

用 `m_apb[2]` 直接操作 I2C 控制器的暫存器（`0x0300_02xx`），從 I2C 裝置 0x50 讀出 EEPROM 前 256 byte（[eeprom_info.sv#L118–L256](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L118-L256)）。

**啟動**：`sys_init` 完成（`i_init`）後再等 32 個 APB 時脈。

**每一輪（共 8 輪，每輪 32 byte）的 APB 序列**：

| `reg_seq` | 位址 | 寫入值 | 用途 |
|---|---|---|---|
| 0 | `0x0300_0200` | 0 | 清除 start |
| 1 | `0x0300_020C` | `CLK_DIV_CNT` | SCL 分頻：`⌈f_APB / 400 kHz / 2⌉`，19.53 MHz 時為 25（390 kHz） |
| 2 | `0x0300_0208` | `{16'h0020, 寫入 byte 數}` | 讀 32 byte（**原始碼註解寫 28 byte，與實際值不符**） |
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

- 程式實際用 `0x8C` 右移，也就是反射多項式 `0x31`（x⁸ + x⁵ + x⁴ + 1，Dallas / Maxim CRC-8），初值 0。檔頭註解寫 x⁸ + x³ + x² + 1 / `0xB0`，與程式不符。（[NT-10](../system/issues.md)）
- 計算範圍是 byte 0–254，`eeprom_crc_err = (CRC ≠ 0)`。但 `fpga/script/eeprom/eeprom_utility.py` 的做法是把 byte 0–254 的 CRC 存在 byte 255，所以照工具正確寫入的 EEPROM，RTL 算出的值通常不為 0。 已用 數值驗證 確認：10000 個由工具寫入的隨機映像中有 9964 個被判為錯誤，而 RTL 算出的值每次都等於 byte 255；正確的判斷應是 `crc != byte255`。
- `eeprom_crc_err` 在 `HOLOLINK_top` 中**沒有連到任何地方**，CRC 結果不影響開機，欄位不論 CRC 是否正確都會被使用。

沒有定義 `ENUM_EEPROM` 時不實例化，改由板級從 `i_mac_addr`、`i_board_sn`、`i_enum_vld` 提供。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `CLK_FREQ` | `100000000` |  |
| `I2C_CLK_FREQ` | `400000` |  |
| `REG_ADDR_BITS` | `8` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_eeprom_info`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L825) | `CLK_FREQ = `APB_CLK_FREQ`、`REG_ADDR_BITS = `EEPROM_REG_ADDR_BITS` |

## 注意事項

### PE-7

**中**｜EEPROM 不存在時 MAC 變成 I2C 資料緩衝 RAM 的上電內容（多數 FPGA 為 0），不保留預設 `CA:FE:C0:FF:EE:00`；`eeprom_info` 不檢查 NACK

- 觸發條件：板子沒有 EEPROM 或 EEPROM 沒回應
- 確認方法：R
- 建議修正：輪詢完成後檢查 `status[3]`（NACK），NACK 時保留預設值並設錯誤旗標
- 定向測試 S12 `dt_eeprom_absent`（系統（`ENUM_EEPROM`，獨立一次模擬））：激勵：時間 0 `force` EEPROM 模型的 SDA 不回 ACK，不跑 `hololink_init()`；判斷：`eeprom_info` 完成後 `mac_addr = CA:FE:C0:FF:EE:00`；在 `41cecaa` 上預期：`X`（硬體上多半是 0），失敗

### PE-8

**低**｜CRC 計算跳過 byte 255 又檢查是否為 0，正確燒錄的 EEPROM 約 99.6 % 判為錯誤；`eeprom_crc_err` 沒有接

- 觸發條件：每次開機
- 確認方法：R + X + N
- 建議修正：見 F-1（見下方）
- 定向測試 S7 `dt_eeprom_crc`（系統）：激勵：EEPROM 模型的 byte 255 寫入 byte 0–254 的 Maxim CRC；判斷：`eeprom_crc_err = 0`；在 `41cecaa` 上預期：為 1，失敗

#### 修正草稿 F-1：EEPROM CRC

[eeprom_info.sv#L301–L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L301-L322)。Maxim CRC-8 是反射、初值 0、沒有 final XOR，把存放的 CRC byte 一起算進去，合法映像的餘數一定是 0（數值驗證 1d）。所以只要刪掉跳過 byte 255 的條件：

```diff
   else if ((state == SEQ_BYTES) && (byte_cntr[1:0] == 2'b11)) begin
-    //Don't include last byte in CRC calc
-    if (!(byte_cntr[7:2]==6'b111111)) begin
-      eeprom_crc <= nextCRC(read_data[31:24], eeprom_crc);
-    end
+    // Include byte 255 (stored CRC): a valid image leaves a zero residue
+    eeprom_crc <= nextCRC(read_data[31:24], eeprom_crc);
   end
```

同時把檔頭註解改成 0x31 / 反射 0x8C。若要讓 CRC 錯誤有作用，還要在 `HOLOLINK_top` 把 `eeprom_crc_err` 接到狀態暫存器，並決定錯誤時是否改用預設 MAC。

### NT-10

**註**｜檔頭寫 CRC 多項式 0xB0，程式是 0x8C（N）

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_init` | 輸入 | 1 |
| `o_apb_m2s` | 輸出 | `apb_m2s` |
| `i_apb_s2m` | 輸入 | `apb_s2m` |
| `eeprom_dval` | 輸出 | 1 |
| `mac_addr` | 輸出 | `[47:0]` |
| `ip_addr` | 輸出 | `[31:0]` |
| `ip_addr_vld` | 輸出 | 1 |
| `board_version` | 輸出 | `[159:0]` |
| `board_sn` | 輸出 | `[55:0]` |
| `eeprom_crc_err` | 輸出 | 1 |

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_eeprom_info`
