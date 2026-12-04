# `bootp`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/bootp/bootp.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv)（482 行）。上層：[`rx_ls_parser`](README.md)（`u_bootp`）。行為說明見 [rx_ls_parser](../../modules/rx_ls_parser.md)。

```mermaid
flowchart LR
  in0(["i_axis_*"])
  in1(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0["u_ctrl_cdc_apb<br/>reg_cdc"]
  n1["bootp_to_axis<br/>vec_to_axis"]
  n2["u_hsb_stat_sync<br/>data_sync"]
  n3["bootp_vend_to_axis<br/>vec_to_axis"]
  n4["axis_to_ciaddr<br/>axis_to_vec"]
  out8(["o_axis_*"])
  out9(["其他"])
  in0 -->|"axis"| logic
  in0 -->|"axis"| n4
  in1 -.->|"5 條訊號"| logic
  in1 -.->|"i_pps, i_ptp"| n0
  in1 -.->|"i_hsb_stat"| n2
  in1 -.->|"bootp_vend_data"| n3
  logic -->|"axis +1"| n1
  logic -->|"axis"| out8
  logic -.->|"6 條訊號"| out9
  n0 -.->|"ptp_sync_vld"| logic
  n0 -.->|"bootp_vend_data"| n3
  n1 -->|"axis"| logic
  n1 -->|"axis"| n3
  n1 -->|"axis"| out8
  n2 -.->|"bootp_vend_data"| n3
  n3 -->|"axis"| logic
  n3 -->|"axis"| out8
  n4 -.->|"bootp_hdr, bootp_hdr_valid"| logic
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_ctrl_cdc_apb` | `reg_cdc` |  | [L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L147-L150) |  |
| `bootp_to_axis` | `vec_to_axis` |  | [L317](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L317-L321) |  |
| `u_hsb_stat_sync` | `data_sync` |  | [L363](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L363-L366) |  |
| `bootp_vend_to_axis` | `vec_to_axis` |  | [L377](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L377-L381) |  |
| `axis_to_ciaddr` | `axis_to_vec` |  | [L424](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/bootp/bootp.sv#L424-L427) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `bootp_to_axis` | `本層邏輯` | axis | `axis_is_busy`、`axis_tuser` |
| `bootp_to_axis` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tvalid` |
| `bootp_to_axis` | `bootp_vend_to_axis` | axis | `axis_tlast` |
| `bootp_vend_to_axis` | `本層邏輯` | axis | `axis_vend_is_busy`、`axis_vend_tuser` |
| `bootp_vend_to_axis` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `axis_to_ciaddr` | `本層邏輯` | bootp_hdr, bootp_hdr_valid | `bootp_hdr`、`bootp_hdr_valid` |
| `u_hsb_stat_sync` | `bootp_vend_to_axis` | bootp_vend_data | `bootp_vend_data` |
| `i_axis_*（輸入）` | `axis_to_ciaddr` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tvalid` |
| `i_axis_*（輸入）` | `本層邏輯` | axis | `i_axis_tuser` |
| `其他（輸入）` | `bootp_vend_to_axis` | bootp_vend_data | `bootp_vend_data` |
| `其他（輸入）` | `本層邏輯` | 5 條訊號 | `i_dev_mac_addr`、`i_eeprom_ip_addr`、`i_eeprom_ip_addr_vld`、`i_init`、`i_pkt_inc` |
| `其他（輸入）` | `u_hsb_stat_sync` | i_hsb_stat | `i_hsb_stat` |
| `其他（輸入）` | `u_ctrl_cdc_apb` | i_pps, i_ptp | `i_pps`、`i_ptp` |
| `u_ctrl_cdc_apb` | `bootp_vend_to_axis` | bootp_vend_data | `bootp_vend_data` |
| `u_ctrl_cdc_apb` | `本層邏輯` | ptp_sync_vld | `ptp_sync_vld` |
| `本層邏輯` | `bootp_to_axis` | axis +1 | `axis_data`、`trigger` |
| `本層邏輯` | `o_axis_*（輸出）` | axis | `o_axis_tuser` |
| `本層邏輯` | `其他（輸出）` | 6 條訊號 | `o_dev_ip_addr`、`o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port`、`o_pld_len` |

</details>
