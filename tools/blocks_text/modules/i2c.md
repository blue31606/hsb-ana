## 注意事項

### PE-5

**中**｜host 的 `set_i2c_clock()` 不分板級固定寫 `clk_cnt = 0x19`，APB 50 / 100 MHz 的板級上 SCL 約 1 / 2 MHz

- 觸發條件：PYNQ、Terasic S10 板級，且 host 呼叫 `set_i2c_clock()`（目前只在 IMX274、IMX715、VB1940 相機驅動的 `setup_clock()`）
- 確認方法：R + X
- 建議修正：host 依 enumeration 的 APB 頻率計算 `clk_cnt`

### PE-6

**低**｜10-bit 位址讀取在 repeated start 後走 `I2C_RS_10b_DEV_ADDR → I2C_RS_DEV_ADDR`，又寫出一次低 8 bit 位址；I2C 規格在 Sr 後只送第一個位址 byte（讀取位元為 1）

- 觸發條件：使用 10-bit 位址的裝置
- 確認方法：R
- 建議修正：`I2C_RS_DEV_ADDR` 在 10-bit 模式跳過

### PE-17

**低**｜I2C、SPI 控制器的輸入沒有同步器（UART 有）；CPNX100、NV MIPI 板級在 `hif_clk` 上同步後送進 APB 時脈的控制器，MPF200 直接接 I/O，只有 S10 在 APB 時脈上同步

- 觸發條件：CPNX100、NV MIPI、MPF200
- 確認方法：R
- 建議修正：在 `i2c` / `spi` 輸入加兩級同步器（比照 `uart.sv` 的 `rx_sync`），或板級改用 APB 時脈同步

### NT-8

**註**｜`status[2]` 名為 arbitration lost，實際是逾時

### NT-15

**註**｜host 檢查 I2C `status[1]`（`I2C_FSM_ERR`），RTL 把這一位固定為 0（`stat_reg[0][1]`，[i2c_ctrl_fsm.sv#L103](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c_ctrl_fsm.sv#L103)），host 的這個錯誤分支不會發生（`tools/check_host_regs.py --reads`）
