# 問題清單

[← top view](@/README.md)

## 分級

| 等級 | 定義 |
|---|---|
| **高** | 正常設定下就可能觸發，造成資料錯誤、資料遺失或功能卡住，而且不容易從 host 端察覺 |
| **中** | 需要特定設定、邊界條件、或不正常的網路狀況才會觸發；觸發後影響明顯 |
| **低** | 影響小、只在少用的功能或極端條件下出現，或有明確的軟體迴避方式 |
| **註** | 註解、命名、死碼、沒有接的訊號；不影響功能 |

方法代號沿用 VERIFICATION：**R** 讀 RTL、**X** 與 host 軟體交叉比對、**I** 推斷、**N** 已用 數值驗證 確認、**M** 已用逐拍模型重現。

每一項放在所屬模組頁的「注意事項」，包含觸發條件、確認方法、建議修正、對應的定向測試設計與修正草稿。**沒有任何一項經過模擬或硬體確認**；修正草稿與定向測試都沒有編譯過。

## 總表

<!-- ISSUE_INDEX -->

## 需要確認的地方

| 項目 | 說明 |
|---|---|
| 階層名稱 | 以 `tools/check_tests.py` 逐層確認：`gen_pack_inst` 外層是 `` `ifdef `` 而不是 if-generate，所以 `u_dut.gen_pack_inst[0]` 正確 |
| ECB 回應 | S1 的 `WR_BLOCK` 回應是 `0x89`，testbench 的 `parse_ecb_response()` 只認得 `WR_DWORD` / `RD_DWORD`，可能印出警告；不影響判斷 |
| SPI 介面 | testbench 把 `i_spi_sdio` 接 0，讀回資料為 0；S2 / S3 只看狀態 |
| 卡死後的狀態 | S2、S3、S4 在現在的 RTL 上會讓對應的控制器卡住，只能 reset。建議每個會卡死的測試獨立一次模擬，或放在最後 |
| S6 / S8 的 opcode | testbench 預設送 UC SEND。`rx_parser` 的 `bth_tx_opcode_match` 在 `ENABLE_ROCE_ACK = 1` 時接受 RC SEND 與 RC WRITE（[rx_parser.sv#L541](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L541)） |
| S11 的流量 | 真實 MAC 在 10G 板級不會背靠背送 60-byte frame；這裡是為了在模擬中重現讀出落後。Terasic S10 的 MAC 在 100G 下每 1.5 拍送一個，效果相同（DP-15） |
| S9 / S10 的 `i_sif_axis_tready` | 測試直接改 testbench 的這個變數；若同時跑 `monitor_sensor_egress()`（HOST2SEN 模式），它會在開始時把 ready 設成 1，要避免同時使用 |
| U2 的 RTS | `uart.sv` 只有在 `rts_n` 為 0 時接受 start bit，測試固定接 0 |

## 不適合定向模擬的項目

| 問題 | 原因 | 建議 |
|---|---|---|
| BR-1（Bridge 大封包） | 本 repo 沒有板級啟用 Bridge，testbench 也沒有 | 先在 `fpga_sensor_top_pkg.svh` 啟用 Bridge |
| PT-1 – PT-5（PTP） | 需要 PTP master 模型 | 寫一個送 Sync / Follow_Up / Delay_Resp 的行為模型 |
| TX-4（`roce_ack` checksum） | 觸發條件是不帶 payload 的 SEND 且 checksum ≤ 3，需刻意構造 IP header | 已用數值驗證確認；模擬時可用 IP identification 欄位調整 checksum |
| PE-5（I2C 速度） | 只是頻率換算 | 已在 [peripherals](@/system/peripherals.md) 計算 |
