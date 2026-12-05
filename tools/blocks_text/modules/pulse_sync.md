[pulse_sync.sv#L20–L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/pulse_sync.sv#L20-L100)：

1. 來源端：每個輸入脈衝讓 `src_pulse_reg` 翻轉一次（toggle）。
2. `data_sync` 2 級同步到目的端。
3. 目的端：偵測同步後的電位變化，輸出一拍脈衝。
4. 兩端都經 `cdc_reset_handshake` 確認 reset 完成；完成前來源端不翻轉、目的端不輸出。

**使用條件**：兩個來源脈衝之間要隔開足夠時間，讓目的端看到每一次翻轉（約 2–3 個目的端時脈）。間隔太短時兩次翻轉互相抵消，**兩個脈衝都會遺失**。檔頭註解也說明：只有來源端在 reset 時，脈衝會遺失。
