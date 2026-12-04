# `data_gen`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/data_gen/data_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv)（317 行）。上層：[`HOLOLINK_top`](../README.md)（`u_sen_rx_data_gen`）。行為說明見 [data_gen](../../modules/data_gen.md)。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0[["u_s_data_gen_apb_reg<br/>s_apb_reg"]]
  n1["u_prbs_lfsr_hc<br/>prbs_lfsr_hc"]
  n2[["u_axis_buffer<br/>axis_buffer"]]
  out6(["o_axis_*"])
  out7(["其他"])
  in0 -->|"APB"| n0
  in1 -.->|"i_pps"| logic
  logic -.->|"stat_reg"| n0
  logic -.->|"crc"| n1
  logic -->|"axis"| n2
  n0 -.->|"axis_tdata, axis_tvalid"| n2
  n0 -.->|"o_data_gen_axis_mux"| out7
  n1 -.->|"crc_next"| logic
  n2 -->|"axis"| out6
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_s_data_gen_apb_reg` | `s_apb_reg` |  | [L100](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L100-L105) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_prbs_lfsr_hc` | `prbs_lfsr_hc` |  | [L234](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L234-L236) |  |
| `u_axis_buffer` | `axis_buffer` |  | [L286](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/data_gen/data_gen.sv#L286-L293) | [axis_buffer](../lib/axis_buffer.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_prbs_lfsr_hc` | `本層邏輯` | crc_next | `crc_next` |
| `u_s_data_gen_apb_reg` | `u_axis_buffer` | axis_tdata, axis_tvalid | `axis_tdata`、`axis_tvalid` |
| `u_s_data_gen_apb_reg` | `其他（輸出）` | o_data_gen_axis_mux | `o_data_gen_axis_mux` |
| `APB（輸入）` | `u_s_data_gen_apb_reg` | APB | `i_apb_m2s` |
| `其他（輸入）` | `本層邏輯` | i_pps | `i_pps` |
| `u_axis_buffer` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `本層邏輯` | `u_axis_buffer` | axis | `axis_tkeep`、`axis_tlast`、`axis_tuser` |
| `本層邏輯` | `u_prbs_lfsr_hc` | crc | `crc` |
| `本層邏輯` | `u_s_data_gen_apb_reg` | stat_reg | `stat_reg` |

</details>
