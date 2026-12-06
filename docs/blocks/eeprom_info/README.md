# `eeprom_info`

位置：[`HOLOLINK_top`](../README.md) › **`eeprom_info`**（`u_eeprom_info`）

## 功能綜觀

開機時經 I2C 從板上 EEPROM 讀出板級資訊（MAC 位址、序號、base IP 等）並檢查 CRC，整個 IP 一份（定義 `ENUM_EEPROM` 時存在）。

讀取期間由本模組以 APB master 控制 I2C 控制器；讀完後把 APB 交還給系統，並輸出讀到的資訊與有效旗標。

原始碼：[`fpga/nv_hsb_ip/sys_init/eeprom_info.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv)（430 行）。分類：控制・暫存器（APB）。

## 方塊圖

[![eeprom_info block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 內部運作

開機時透過 I2C 從板上 EEPROM 讀出板資訊。讀取期間（`state != SEQ_DONE`）APB 主端由本模組的 `eth_apb_m2s` 控制，讀完才交還給系統（`sys_apb_m2s`）。每次 APB 讀回成功（`penable && pready`）時，依目前讀到的 EEPROM byte 位置 `byte_cntr` 把資料（小端序，逐 byte 反轉）放進對應欄位：0x14–0x27 是 `board_version`（20 byte），0x3C 是 `ip_addr`，0x40 的值等於 0x17 時 `ip_addr_vld` 才成立，0x44–0x49 是 `mac_addr`，0x4A–0x50 是 `board_sn`。未讀到前各欄位用 reset 預設值（例如 MAC `CA:FE:C0:FF:EE:00`）。`eeprom_crc_err` 在 EEPROM 內容的 CRC 檢查不為 0 時成立。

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

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `DV_REDUCED`

定義時 `SCALE_TIMERS_BY = 11`，否則 0；用於縮短內部計時器（如 `FIVE_MS_CNT` 等等待時間）以加快模擬。

只有宣告、assign 或 always 的分支：

- 定義了 `DV_REDUCED`：[L45–L47](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L45-L47)
- `else`：未定義 DV_REDUCED：[L47–L49](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L47-L49)

設定值：

- `DV_REDUCED`：各板級都未定義

## 參考

<details markdown="1"><summary>參數（3）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `CLK_FREQ` | `100000000` |  |
| `I2C_CLK_FREQ` | `400000` |  |
| `REG_ADDR_BITS` | `8` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_eeprom_info`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L825) | `CLK_FREQ = `APB_CLK_FREQ`、`REG_ADDR_BITS = `EEPROM_REG_ADDR_BITS` |

</details>

<details markdown="1"><summary>埠（12）</summary>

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

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`u_eeprom_info`）
