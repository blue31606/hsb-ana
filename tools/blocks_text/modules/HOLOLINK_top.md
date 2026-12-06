HSB IP 的頂層。左邊是 host 埠（HIF）與感測器埠（SIF）的輸入，右邊是送往 MAC 的輸出；中間依功能分成 Data Plane（`packetizer_top` → `dp_pkt_top` → `eth_pkt`）、控制平面（`rx_parser` → `rx_ls_parser`、APB 暫存器）、PTP、感測器 TX、周邊控制器。每個方塊都可以點進去，一路往下到沒有子 instance 的模組。

Bridge 模式（`BRIDGE_IF_INST`）、測試資料產生器（`SIF_RX_DATA_GEN`）等由 `ifdef 選擇的 instance 都畫在圖上，以虛線框表示；實際合成哪些由板級的 `HOLOLINK_def.svh` 決定。

### 系統層級

| 頁面 | 內容 |
|---|---|
| [架構總覽](@/system/overview.md) | HSB 在 FPGA 裡的位置、時脈域與跨時脈地圖、編譯參數、資料路徑全貌、`eth_pkt` 輸入埠分配 |
| [位址空間與 RAM](@/system/memory-map.md) | 解碼層級與位址表 |
| [暫存器總表](@/system/registers.md) | 全部 APB 暫存器 |
| [暫存器與 RAM 對照總表](@/system/regmap.md) | 每個暫存器的位元欄位與 RTL 接線、APB RAM 的配置（含 4K / 非 4K） |
| [周邊控制器總覽](@/system/peripherals.md) | I2C / SPI / UART / GPIO 的共通部分 |
| [跨時脈元件](@/system/cdc.md) | CDC 元件與 HSB 中的使用位置 |
| [共用元件](@/lib/README.md) | `lib_axis/`、`lib_apb/`、`misc/` 的元件一覽 |
| [圖的讀法](@/system/reading.md) | 顏色、擺放、連線與頁面順序的規則 |

### 匯流排多工（`HOLOLINK_top`）

[L1036–L1131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1036-L1131)：

| | 選中的匯流排 | 未選中的匯流排 |
|---|---|---|
| SPI | 驅動 CS、SCK、SDIO | CS = 1、SCK = 0、SDIO 不驅動 |
| I2C | SCL / SDA 由控制器驅動 | `*_en = 1`（釋放，open-drain 拉高） |

一次只能使用一組匯流排。
