HSB IP 的頂層。左邊是 host 埠（HIF）與感測器埠（SIF）的輸入，右邊是送往 MAC 的輸出；中間依功能分成 Data Plane（`packetizer_top` → `dp_pkt_top` → `eth_pkt`）、控制平面（`rx_parser` → `rx_ls_parser`、APB 暫存器）、PTP、感測器 TX、周邊控制器。每個方塊都可以點進去，一路往下到沒有子 instance 的模組。

Bridge 模式（`BRIDGE_IF_INST`）、測試資料產生器（`SIF_RX_DATA_GEN`）等由 `ifdef 選擇的 instance 都畫在圖上，以虛線框表示；實際合成哪些由板級的 `HOLOLINK_def.svh` 決定（見[板級整合](@/system/boards.md)）。

### 系統層級

| 頁面 | 內容 |
|---|---|
| [架構總覽](@/system/overview.md) | HSB 在 FPGA 裡的位置、時脈域與跨時脈地圖、編譯參數、資料路徑全貌、`eth_pkt` 輸入埠分配 |
| [端到端流程](@/system/flow.md) | 上電、enumeration、控制平面、時間同步、設定 Data Plane、一個 frame 的傳送 |
| [效能分析](@/system/performance.md) | 介面頻寬、封包效率、封包間隔逐拍模型、延遲、反壓鏈 |
| [板級整合](@/system/boards.md) | 各板級的設定比較、周邊與感測器接收路徑 |
| [位址空間與 RAM](@/system/memory-map.md) | 解碼層級與位址表 |
| [暫存器總表](@/system/registers.md) | 全部 APB 暫存器 |
| [周邊控制器總覽](@/system/peripherals.md) | I2C / SPI / UART / GPIO 的共通部分 |
| [跨時脈元件與使用檢查](@/system/cdc.md) | CDC 元件與 HSB 中的使用檢查 |
| [參考設計周邊](@/system/ref_design.md) | `ref_design/`：不在 `HOLOLINK_top` 內、給板級 top 選用的模組 |
| [模擬環境](@/system/testbench.md) | 上游的 `nv_hsb_ip_simple_tb` |
| [問題清單](@/system/issues.md) | 全部問題的索引（每項的內容在所屬模組頁） |
| [共用元件](@/lib/README.md) | `lib_axis/`、`lib_apb/`、`misc/` 的元件一覽 |
| [圖的讀法](@/system/reading.md) | 顏色、擺放、連線與頁面順序的規則 |

### 匯流排多工（`HOLOLINK_top`）

[L1036–L1131](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1036-L1131)：

| | 選中的匯流排 | 未選中的匯流排 |
|---|---|---|
| SPI | 驅動 CS、SCK、SDIO | CS = 1、SCK = 0、SDIO 不驅動 |
| I2C | SCL / SDA 由控制器驅動 | `*_en = 1`（釋放，open-drain 拉高） |

一次只能使用一組匯流排。

## 注意事項

### TX-8

**中**｜每個 `pause_gen` 都接 `tx_pause_quanta[0]`，其他 SIF TX 的 quanta 無效

- 觸發條件：多個 SIF TX 設定不同的 quanta
- 確認方法：R
- 建議修正：見 F-6（見下方）
- 定向測試 S10 `dt_pause_quanta`（系統（`SENSOR_TX_IF_INST ≥ 2`））：激勵：sensor 0 quanta `0x1111`、不啟用 PAUSE；sensor 1 quanta `0x2222`、AFULL = 1、輸出停住，送一包給 sensor 1；判斷：PAUSE 請求上升時 `pause_gen.i_pause_time = 0x2222`；在 `41cecaa` 上預期：`0x1111`，失敗

#### 修正草稿 F-6：pause quanta 索引

[HOLOLINK_top.sv#L1747](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1747)：`pause_gen` 是每個 host 埠一份，而 quanta 是每個 SIF TX 一份。正確的接法取決於 pause 要求來自哪個 SIF TX：

```diff
-          .i_pause_time           ( tx_pause_quanta[0]                    ),
+          .i_pause_time           ( tx_pause_quanta[pause_src_idx[i]]     ),  // SIF TX that raised host_pause_req[i]
```

`pause_src_idx` 需要在產生 `host_pause_req` 的地方一併記錄。如果一個 host 埠只對應一個 SIF TX，可以直接用固定的對應表。

### NT-1

**註**｜`eth_pkt` 輸入埠的註解順序與實際不符（[overview §6](@/system/overview.md#6-eth_pkt-輸入埠分配)）
