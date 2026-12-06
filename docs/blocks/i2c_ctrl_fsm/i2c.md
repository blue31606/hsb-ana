# `i2c`

位置：[`HOLOLINK_top`](../README.md) › [`i2c_ctrl_fsm`](README.md) › **`i2c`**（`i2c_ctrl_byte_inst`）

原始碼：[`fpga/nv_hsb_ip/i2c/i2c.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/i2c/i2c.sv)（305 行）。分類：周邊介面。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![i2c block view](i2c.svg)](i2c.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在下方的埠表）。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](i2c-logic.md) | I2C 位元組層控制器（一次一個 byte）。 |

## 運作

I2C 位元組層控制器（一次一個 byte）。時脈：`clk_div_cnt` 分頻產生 `tick`，每個 I2C 位元分成四相（`pcnt` 0–3），SCL 在第 1、3 相改變，SDA 在 tick 時更新，所以 SDA 永遠在 SCL 為低時切換。狀態機 IDLE 依命令（`start` / `read` / `write` / `stop`）進 START、RESTART（已在 busy 中又要 start）、WRITE、READ 或 STOP；WRITE / READ 以 `idx` 從第 7 位數到第 0 位，每位元四相，讀取時在每位元取樣 `sda_i` 存入 `dout_r`；之後進 ACK（讀取時可選 ACK_STRETCH 延長）——寫入時取樣從端的 ACK 成 `ack_out`，讀取時送出 `ack_in`。從端拉住 SCL（clock stretching，`scl_oen && !scl_i`）時分頻計數暫停。`timeout_cnt` 在 SDA / SCL 被拉低或 busy 時累加，達到 `i2c_scl_timeout` 就設 arbitration lost（`al`），立即回 IDLE。

## 埠

<details><summary>24 個埠</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `clk` | 輸入 | 1 |
| `rst` | 輸入 | 1 |
| `ena` | 輸入 | 1 |
| `i2c_scl_timeout` | 輸入 | `[31:0]` |
| `clk_cnt` | 輸入 | `[15:0]` |
| `start` | 輸入 | 1 |
| `stop` | 輸入 | 1 |
| `read` | 輸入 | 1 |
| `write` | 輸入 | 1 |
| `ack_stretch` | 輸入 | 1 |
| `ack_in` | 輸入 | 1 |
| `din` | 輸入 | `[7:0]` |
| `ack_out` | 輸出 | 1 |
| `cmd_ack` | 輸出 | 1 |
| `i2c_busy` | 輸出 | 1 |
| `i2c_al` | 輸出 | 1 |
| `idle` | 輸出 | 1 |
| `dout` | 輸出 | `[7:0]` |
| `scl_i` | 輸入 | 1 |
| `scl_o` | 輸出 | 1 |
| `scl_oen` | 輸出 | 1 |
| `sda_i` | 輸入 | 1 |
| `sda_o` | 輸出 | 1 |
| `sda_oen` | 輸出 | 1 |

</details>

## 被誰使用

- [`i2c_ctrl_fsm`](README.md)：`i2c_ctrl_byte_inst`
