# `ecb_rdwr_ctrl`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv)（777 行）。上層：[`rx_ls_parser`](README.md)（`ecb_rdwr_ctrl_inst`）。行為說明見 [rx_ls_parser](../../modules/rx_ls_parser.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_axis_*"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0[["u_reg_map<br/>s_apb_reg"]]
  n1[["u_axis_buffer<br/>axis_buffer"]]
  n2["ecb_to_axis_rdresp<br/>vec_to_axis"]
  n3["ecb_to_axis_roce_hdr<br/>vec_to_axis"]
  n4["u_apb_stat_sync<br/>data_sync"]
  n5["u_apb_ctrl_sync<br/>data_sync"]
  n6["u_rddata_sync<br/>data_sync"]
  n7["u_cmd_addr_sync<br/>data_sync"]
  out11(["APB"])
  out12(["o_axis_*"])
  out13(["其他"])
  in0 -->|"APB"| n0
  in1 -->|"axis"| logic
  in1 -->|"axis"| n1
  logic -.->|"stat_reg"| n0
  logic -->|"axis"| n1
  logic -.->|"resp_data, resp_trigger"| n2
  logic -.->|"ecb_is_roce, resp_trigger"| n3
  logic -.->|"apb_cmd_done, cmd_err"| n4
  logic -.->|"apb_send_cmd"| n5
  logic -.->|"cmd_rddata"| n6
  logic -.->|"cmd_addr"| n7
  logic -->|"axis"| out12
  logic -->|"axis +5"| out13
  n0 -.->|"roce_hdr_data"| n3
  n1 -->|"axis"| logic
  n1 -->|"axis"| out12
  n2 -->|"axis +1"| logic
  n2 -->|"axis"| out12
  n3 -->|"axis +1"| logic
  n3 -->|"axis"| out12
  n4 -.->|"apb_cmd_done_sync, cmd_err_sync"| logic
  n5 -.->|"apb_send_cmd_sync"| logic
  n6 -.->|"apb_axis_tdata"| n1
  n7 -->|"APB"| out11
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L75](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L75-L80) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_axis_buffer` | `axis_buffer` |  | [L506](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L506-L513) | [axis_buffer](../lib/axis_buffer.md) |
| `ecb_to_axis_rdresp` | `vec_to_axis` |  | [L579](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L579-L582) |  |
| `ecb_to_axis_roce_hdr` | `vec_to_axis` |  | [L605](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L605-L608) |  |
| `u_apb_stat_sync` | `data_sync` |  | [L651](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L651-L655) |  |
| `u_apb_ctrl_sync` | `data_sync` |  | [L662](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L662-L666) |  |
| `u_rddata_sync` | `data_sync` |  | [L673](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L673-L677) |  |
| `u_cmd_addr_sync` | `data_sync` |  | [L684](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ecb/ecb_rdwr_ctrl.sv#L684-L688) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_apb_stat_sync` | `本層邏輯` | apb_cmd_done_sync, cmd_err_sync | `apb_cmd_done_sync`、`cmd_err_sync` |
| `u_apb_ctrl_sync` | `本層邏輯` | apb_send_cmd_sync | `apb_send_cmd_sync` |
| `u_cmd_addr_sync` | `APB（輸出）` | APB | `o_apb_m2s` |
| `u_rddata_sync` | `u_axis_buffer` | apb_axis_tdata | `apb_axis_tdata` |
| `u_reg_map` | `ecb_to_axis_roce_hdr` | roce_hdr_data | `roce_hdr_data` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_axis_buffer` | axis | `apb_axis_tdata` |
| `i_axis_*（輸入）` | `本層邏輯` | axis | `i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `ecb_to_axis_rdresp` | `本層邏輯` | axis +1 | `resp_vec_is_busy`、`vec_axis_tlast`、`vec_axis_tvalid` |
| `ecb_to_axis_roce_hdr` | `o_axis_*（輸出）` | axis | `o_axis_tdata` |
| `ecb_to_axis_roce_hdr` | `本層邏輯` | axis +1 | `roce_axis_tlast`、`roce_axis_tvalid`、`roce_hdr_is_busy` |
| `u_axis_buffer` | `o_axis_*（輸出）` | axis | `o_axis_tdata` |
| `u_axis_buffer` | `本層邏輯` | axis | `rsp_axis_tlast`、`rsp_axis_tvalid` |
| `ecb_to_axis_rdresp` | `o_axis_*（輸出）` | axis | `o_axis_tdata` |
| `本層邏輯` | `u_axis_buffer` | axis | `apb_axis_tlast`、`apb_axis_tvalid` |
| `本層邏輯` | `u_apb_stat_sync` | apb_cmd_done, cmd_err | `apb_cmd_done`、`cmd_err` |
| `本層邏輯` | `u_apb_ctrl_sync` | apb_send_cmd | `apb_send_cmd` |
| `本層邏輯` | `u_cmd_addr_sync` | cmd_addr | `cmd_addr` |
| `本層邏輯` | `u_rddata_sync` | cmd_rddata | `cmd_rddata` |
| `本層邏輯` | `ecb_to_axis_roce_hdr` | ecb_is_roce, resp_trigger | `ecb_is_roce`、`resp_trigger` |
| `本層邏輯` | `其他（輸出）` | axis +5 | `o_axis_is_roce`、`o_dev_udp_port`、`o_host_ip_addr`、`o_host_mac_addr`、`o_host_udp_port`、`o_pld_len` |
| `本層邏輯` | `o_axis_*（輸出）` | axis | `o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `本層邏輯` | `ecb_to_axis_rdresp` | resp_data, resp_trigger | `resp_data`、`resp_trigger` |
| `本層邏輯` | `u_reg_map` | stat_reg | `stat_reg` |

</details>
