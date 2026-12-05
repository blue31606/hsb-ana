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

## 注意事項

### BR-9

**低**｜SIF 學習請求與 host 查詢同一拍時，授權照給、寫入被壓掉，學習遺失

- 觸發條件：SIF 與 host 流量同時存在
- 確認方法：R
- 建議修正：仲裁器的 `idle` 接 `!(\|i_mac_req)`，或 `mac_valid` 只在 `cam_wr` 時清除
