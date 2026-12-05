# `dp_pkt_top`：Eth RAM（eth_ram）

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **Eth RAM（eth_ram）**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：MAC・IP・UDP・checksum・VLAN

每個 VP 一筆的 **Ethernet / IPv4 / UDP 標頭快取**（`eth_ram[N_INPT]`，[L355–L378](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L355-L378)），欄位見下表（[L530–L540](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L530-L540)）。目的 MAC、IP、UDP 埠與 VLAN 是設定 RAM 的內容，IPv4 header checksum 則要經過 7 級加法樹才算得出來（[L1188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1188)）；每一包都重讀、重算會拉長封包之間的空檔。所以 header FSM 只在 frame 第一包把整段設定讀完、算好 checksum，在 CALC 狀態的 `fsm_cnt` = 17 那拍寫進 Eth RAM（[L921](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L921)）；同一個 frame 的中間封包只讀前 7 個設定 word，MAC / IP / UDP / checksum / VLAN 直接從這裡讀出（FSM 不在 IDLE 時持續讀，[L926](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L926)）。例外：單包模式（`md_disable`）送 imm 封包時保留舊的 checksum，避免重算。

[![Eth RAM（eth_ram）](dp_pkt_top-ethram.svg)](dp_pkt_top-ethram.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Eth RAM 每筆欄位

| 位元 | 名稱 | 來源（frame 第一包） |
|---|---|---|
| `[47:0]` | 目的 MAC | 設定 RAM DP_HOST_MAC_LOW / HIGH |
| `[79:48]` | 目的 IP | 設定 RAM DP_HOST_IP |
| `[95:80]` | 目的 UDP 埠 | 設定 RAM DP_HOST_UDP_PORT[15:0] |
| `[111:96]` | IPv4 header checksum | 7 級加法樹算出（單包模式的 imm 封包保留舊值） |
| `[112+W_USER-1:112]` | tuser（VLAN） | 設定 RAM DP_VLAN |

## 存取時機

| 動作 | 時機 |
|---|---|
| 寫 | CALC 狀態且 fsm_cnt = 17（只有讀完整段設定的 frame 第一包會到這裡） |
| 讀 | FSM 不在 IDLE 時持續讀，位址 = 這次選中的 VP |

## 與其他邏輯的關係

| 對象 | 關係 |
|---|---|
| [header FSM（roce_state）](dp_pkt_top-fsm.md) | 寫（fsm_cnt 17）／讀 |
