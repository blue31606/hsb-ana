# `routing_table`

位置：[`HOLOLINK_top`](../README.md) › **`routing_table`**（`u_routing_table`）

## 功能綜觀

Bridge 模式的 MAC 位址表，整個 IP 一份。

從各感測器介面收到的封包學習來源 MAC（寫入 CAM），`bridge_pkt_proc` 以目的 MAC 查詢時回傳對應的感測器介面；並判斷封包是否為 PTP Delay_Req。

原始碼：[`fpga/nv_hsb_ip/routing_table/routing_table.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv)（241 行）。分類：封包資料路徑。

## 方塊圖

[![routing_table block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `axis_to_destmac` | [`axis_to_vec`](../lib/axis_to_vec.md) | 每個感測器輸入一份：收集封包開頭的 header，取出來源 MAC 位址，並判斷是否為 PTP Delay_Req。 |
| `u_rrarb_host` | [`rrarb`](../lib/rrarb.md) | 在多個 host 埠的查表請求（`i_mac_req`）之間輪流授權，一次處理一個查詢。 |
| `u_rrarb_sensor` | [`rrarb`](../lib/rrarb.md) | 在多個感測器輸入的來源 MAC 之間輪流授權，被選中的 MAC 寫入 CAM（`wr_idx` 為該輸入編號）。 |
| `routing_cam` | [`cam`](../lib/cam.md) | MAC 位址的 CAM（深度 `DEPTH`）：寫入時記錄 MAC → 感測器輸入編號，讀取時以目的 MAC 查出對應的輸入。 |
| 本層邏輯「本層邏輯」 | — | bridge 模式的 MAC 學習與查詢表。 |

### `axis_to_destmac`（axis_to_vec）

每個感測器輸入一份：收集封包開頭的 header，取出來源 MAC 位址，並判斷是否為 PTP Delay_Req。

- 輸入來自：埠 `i_axis_*`（axis_handshake_*、i_axis_*）
- 輸出送往：本層邏輯「本層邏輯」（hdr_data、hdr_valid）
- 參數：`AXI_DWIDTH = W_DATA`、`DATA_WIDTH = 128`
- 所在區塊：for（i<N_INPT）
- 原始碼：[L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L68-L71)

### `u_rrarb_host`（rrarb）

在多個 host 埠的查表請求（`i_mac_req`）之間輪流授權，一次處理一個查詢。

- 輸入來自：本模組的輸入埠（i_mac_req）；本層邏輯「本層邏輯」（rrarb_idle）
- 輸出送往：本層邏輯「本層邏輯」（dest_val）
- 參數：`WIDTH = N_HOST`
- 原始碼：[L136](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L136-L138)

### `u_rrarb_sensor`（rrarb）

在多個感測器輸入的來源 MAC 之間輪流授權，被選中的 MAC 寫入 CAM（`wr_idx` 為該輸入編號）。

- 輸入來自：本層邏輯「本層邏輯」（mac_valid、rrarb_idle）
- 輸出送往：本層邏輯「本層邏輯」（mac_grant、wr_idx）
- 參數：`WIDTH = N_INPT`
- 原始碼：[L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L147-L149)

### `routing_cam`（cam）

MAC 位址的 CAM（深度 `DEPTH`）：寫入時記錄 MAC → 感測器輸入編號，讀取時以目的 MAC 查出對應的輸入。

- 輸入來自：本層邏輯「本層邏輯」（cam_del 等 4 條）
- 輸出送往：本層邏輯「本層邏輯」（cam_data_val、cam_rd_data）
- 參數：`W_DATA = N_INPT`、`W_KEY = 48`（其餘參數直接沿用本模組的同名參數）
- 原始碼：[L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L178-L182)

### 本層邏輯「本層邏輯」

bridge 模式的 MAC 學習與查詢表。學習：每個 sensor 輸入收到封包 header（`hdr_valid` 上升）時取出來源 MAC（`hdr_data[95:48]`）放進 `mac_data`，`mac_valid` 等待 `u_rrarb_sensor` 授權；CAM 空閒時（沒有查詢請求）把「來源 MAC → 這個輸入的 one-hot」寫進 `routing_cam`。查詢：host 端送來 `i_mac_req` 時（查詢優先於學習），用 `u_rrarb_host` 選一個 host 埠，以它的目的 MAC 查 CAM；兩拍後得到結果 `o_dest_port`：廣播 MAC 或 PTP 多播位址送所有埠、全 0 MAC 丟棄、其餘用 CAM 查到的埠。另外偵測 PTP：目的位址是可轉發的 PTP 多播時拉 `o_chk_del_req`，Ethernet type 是 PTP 且訊息型別是 Delay_Req 時拉 `o_is_del_req`，給 bridge 計算駐留時間。

- 輸入來自：`routing_cam`（cam_data_val、cam_rd_data）；`u_rrarb_host`（dest_val）；`axis_to_destmac`（hdr_data、hdr_valid）；本模組的輸入埠（i_mac_addr）；`u_rrarb_sensor`（mac_grant、wr_idx）
- 輸出送往：`routing_cam`（cam_del 等 4 條）；`u_rrarb_sensor`（mac_valid、rrarb_idle）；本模組的輸出埠（o_chk_del_req 等 4 條）；`u_rrarb_host`（rrarb_idle）
- 詳細說明：[本層邏輯](routing_table-logic.md)

## 運作細節

### `routing_table`

- **學習**：只從 SIF 埠學。每個 SIF 封包的前 16 byte 被攤平，取 src MAC 寫入 CAM（data = 來源 SIF 的 one-hot）。CAM 已有相同 key 時不重寫；CAM 滿了就不再學。**沒有老化，也沒有刪除**（`cam_del` 恆為 0）。
- **學習細節**（[routing_table.sv#L85–L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L85-L104)）：每個 SIF 輸入用 `axis_to_vec` 攤平前 16 byte，`hdr_valid` 上升緣時取 byte 6–11（src MAC）並設 `mac_valid`；多個 SIF 同時有待學習的 MAC 時由 `rrarb` 輪流寫入。
- **查詢**：host 埠的封包用 dest MAC 查 CAM，**查詢優先於學習**（`|i_mac_req` 時不寫入，[routing_table.sv#L193–L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L193-L202)）。多個 host 同時查詢時依 `rrarb` 輪流；結果經 2 級暫存（`rr_cam_key`、`rr_dest_val`）後輸出。

  | dest MAC | 目的埠 |
  |---|---|
  | `FF:FF:FF:FF:FF:FF`、PTP multicast（`01:1B:19:00:00:00`、`01:80:C2:00:00:0E`） | 全部 |
  | 全 0 | 丟棄 |
  | CAM 命中 | 對應 SIF 埠 |
  | CAM 未命中（含其他 multicast，例如 IPv4 `01:00:5E:*`、IPv6 `33:33:*`） | `cam` 未命中時 `match_idx = 0`，輸出 `ram[0]` 的資料，而 `routing_table` 不看 `cam_data_val`。entry 0 還空著時資料是 0，等於**丟棄**；新 entry 寫在空位中，entry 0 最後才被填，**CAM 填滿 64 筆後，所有未命中都會被送到 entry 0 的 SIF 埠** |

- 同時辨識 SIF 端的 PTP Delay_Req（`o_is_del_req`），給 residence time 計算用。

CAM（`misc/cam.sv`）是平行比對的暫存器陣列，比對與寫入各有一拍暫存。

## 參考

<details markdown="1"><summary>參數（5）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_INPT` | `2` | Number of AXI stream inputs |
| `N_HOST` | `2` | Number of Host ports |
| `W_DATA` | `64` | Width of AXI stream interfaces in bits, byte align |
| `DEPTH` | `64` |  |
| `W_KEEP` | `W_DATA/8` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_routing_table`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1232) | `N_INPT = `BRIDGE_IF_INST`、`N_HOST = `HOST_IF_INST`、`W_DATA = `HOST_WIDTH`、`DEPTH = 64` |

</details>

<details markdown="1"><summary>連線明細（11）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `routing_cam` | `本層邏輯` | cam_data_val、cam_rd_data | `cam_data_val`、`cam_rd_data` |
| `u_rrarb_host` | `本層邏輯` | dest_val | `dest_val` |
| `axis_to_destmac` | `本層邏輯` | hdr_data、hdr_valid | `hdr_data`、`hdr_valid` |
| `i_axis_*（輸入）` | `axis_to_destmac` | axis_handshake_*、i_axis_* | `axis_handshake`、`i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser` |
| `其他（輸入）` | `本層邏輯` | i_mac_addr | `i_mac_addr` |
| `其他（輸入）` | `u_rrarb_host` | i_mac_req | `i_mac_req` |
| `u_rrarb_sensor` | `本層邏輯` | mac_grant、wr_idx | `mac_grant`、`wr_idx` |
| `本層邏輯` | `routing_cam` | cam_del 等 4 條 | `cam_del`、`r_cam_key`、`r_cam_wr`、`r_cam_wr_data` |
| `本層邏輯` | `u_rrarb_sensor` | mac_valid、rrarb_idle | `mac_valid`、`rrarb_idle` |
| `本層邏輯` | `其他（輸出）` | o_chk_del_req 等 4 條 | `o_chk_del_req`、`o_dest_port`、`o_dest_val`、`o_is_del_req` |
| `本層邏輯` | `u_rrarb_host` | rrarb_idle | `rrarb_idle` |

</details>

<details markdown="1"><summary>埠（14）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_clk` | 輸入 | 1 |
| `i_rst` | 輸入 | 1 |
| `i_axis_tvalid` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tready` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tlast` | 輸入 | `[N_INPT-1:0]` |
| `i_axis_tdata` | 輸入 | `[W_DATA-1:0]` |
| `i_axis_tkeep` | 輸入 | `[W_KEEP-1:0]` |
| `i_axis_tuser` | 輸入 | `[N_INPT-1:0]` |
| `i_mac_addr` | 輸入 | `[47:0]` |
| `i_mac_req` | 輸入 | `[N_HOST-1:0]` |
| `o_dest_port` | 輸出 | `[N_INPT+N_HOST-1:0]` |
| `o_dest_val` | 輸出 | `[N_HOST-1:0]` |
| `o_chk_del_req` | 輸出 | `[N_INPT-1:0]` |
| `o_is_del_req` | 輸出 | `[N_INPT-1:0]` |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`u_routing_table`）
