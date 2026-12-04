# `ptp_dly`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/ptp/ptp_dly.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv)（440 行）。上層：[`ptp_top`](README.md)（`u_ptp_dly`）。

```mermaid
flowchart LR
  in0(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0["u_ptp_egress_data_cdc<br/>reg_cdc"]
  out3(["其他"])
  in0 -->|"axis +17"| logic
  in0 -.->|"i_ptp_domain, majorSdoId"| n0
  logic -->|"axis +10"| n0
  logic -.->|"9 條訊號"| out3
  n0 -.->|"12 條訊號"| logic
  n0 -.->|"o_ptp_tx_len"| out3
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_ptp_egress_data_cdc` | `reg_cdc` |  | [L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L165-L167) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_ptp_egress_data_cdc` | `本層邏輯` | 12 條訊號 | `controlField_sync`、`eth_mac_addr_sync`、`logMessageInterval_sync`、`majorSdoId_sync`、`messageLength_sync`、`msg_type_sync`、`pdly_req_tx_vld_sync`、`ptp_domain_sync` …（共 12） |
| `其他（輸入）` | `本層邏輯` | axis +17 | `i_cf_ns`、`i_dev_mac_addr`、`i_dly_req`、`i_dly_resp_msg_vld`、`i_is_1588_p2p`、`i_nano_sec`、`i_pdly_req_msg_vld`、`i_pdly_resp_follow_up_msg_vld` …（共 19） |
| `其他（輸入）` | `u_ptp_egress_data_cdc` | i_ptp_domain, majorSdoId | `i_ptp_domain`、`majorSdoId` |
| `u_ptp_egress_data_cdc` | `其他（輸出）` | o_ptp_tx_len | `o_ptp_tx_len` |
| `本層邏輯` | `u_ptp_egress_data_cdc` | axis +10 | `controlField`、`eth_mac_addr`、`logMessageInterval`、`messageLength`、`msg_type`、`pdly_req_tx_vld`、`ptp_tx_len`、`req_src_portid` …（共 11） |
| `本層邏輯` | `其他（輸出）` | 9 條訊號 | `o_dly_cf_ns`、`o_dly_follow_up_cf_ns`、`o_dly_ld`、`o_dly_t1_ts`、`o_dly_t2_ts`、`o_dly_t3_ts`、`o_dly_t4_ts`、`o_ptp_tx_data` …（共 9） |

</details>
