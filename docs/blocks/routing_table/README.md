# `routing_table`

位置：[`HOLOLINK_top`](../README.md) › **`routing_table`**（`u_routing_table`）

原始碼：[`fpga/nv_hsb_ip/routing_table/routing_table.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv)（241 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![routing_table block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](routing_table-logic.md) | bridge 模式的 MAC 學習與查詢表。 |

## 說明

### `routing_table`

- **學習**：只從 SIF 埠學。每個 SIF 封包的前 16 byte 被攤平，取 src MAC 寫入 CAM（data = 來源 SIF 的 one-hot）。CAM 已有相同 key 時不重寫；CAM 滿了就不再學。**沒有老化，也沒有刪除**（`cam_del` 恆為 0）。
- **學習細節**（[routing_table.sv#L85–L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L85-L104)）：每個 SIF 輸入用 `axis_to_vec` 攤平前 16 byte，`hdr_valid` 上升緣時取 byte 6–11（src MAC）並設 `mac_valid`；多個 SIF 同時有待學習的 MAC 時由 `rrarb` 輪流寫入。
- **查詢**：host 埠的封包用 dest MAC 查 CAM，**查詢優先於學習**（`|i_mac_req` 時不寫入，[routing_table.sv#L193–L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L193-L202)）。多個 host 同時查詢時依 `rrarb` 輪流；結果經 2 級暫存（`rr_cam_key`、`rr_dest_val`）後輸出。

  | dest MAC | 目的埠 |
  |---|---|
  | `FF:FF:FF:FF:FF:FF`、PTP multicast（`01:1B:19:00:00:00`、`01:80:C2:00:00:0E`） | 全部 |
  | 全 0 | 丟棄 |
  | CAM 命中 | 對應 SIF 埠 |
  | CAM 未命中（含其他 multicast，例如 IPv4 `01:00:5E:*`、IPv6 `33:33:*`） | `cam` 未命中時 `match_idx = 0`，輸出 `ram[0]` 的資料，而 `routing_table` 不看 `cam_data_val`。entry 0 還空著時資料是 0，等於**丟棄**；新 entry 寫在空位中，entry 0 最後才被填，**CAM 填滿 64 筆後，所有未命中都會被送到 entry 0 的 SIF 埠**（R） |

- 同時辨識 SIF 端的 PTP Delay_Req（`o_is_del_req`），給 residence time 計算用。

CAM（`misc/cam.sv`）是平行比對的暫存器陣列，比對與寫入各有一拍暫存。

## 參數

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `N_INPT` | `2` | Number of AXI stream inputs |
| `N_HOST` | `2` | Number of Host ports |
| `W_DATA` | `64` | Width of AXI stream interfaces in bits, byte align |
| `DEPTH` | `64` |  |
| `W_KEEP` | `W_DATA/8` |  |

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`u_routing_table`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1232) | `N_INPT = `BRIDGE_IF_INST`、`N_HOST = `HOST_IF_INST`、`W_DATA = `HOST_WIDTH`、`DEPTH = 64` |

## 注意事項

### BR-9

**低**｜SIF 學習請求與 host 查詢同一拍時，授權照給、寫入被壓掉，學習遺失

- 觸發條件：SIF 與 host 流量同時存在
- 確認方法：R
- 建議修正：仲裁器的 `idle` 接 `!(\|i_mac_req)`，或 `mac_valid` 只在 `cam_wr` 時清除

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `axis_to_destmac` | [`axis_to_vec`](../lib/axis_to_vec.md) | for（i<N_INPT） | [L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L68-L71) |
| `u_rrarb_host` | [`rrarb`](../lib/rrarb.md) |  | [L136](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L136-L138) |
| `u_rrarb_sensor` | [`rrarb`](../lib/rrarb.md) |  | [L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L147-L149) |
| `routing_cam` | [`cam`](../lib/cam.md) |  | [L178](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/routing_table/routing_table.sv#L178-L182) |

<details><summary>連線明細</summary>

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

## 埠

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

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`u_routing_table`
