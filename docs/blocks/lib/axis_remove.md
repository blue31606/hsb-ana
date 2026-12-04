# `axis_remove`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_remove.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv)（426 行）。上層：[`rx_parser`](../rx_parser/README.md)（`u_vlan_remove`）。

```mermaid
flowchart LR
  in0(["i_axis_rx_*"])
  in1(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0["u_axis_reg<br/>axis_reg"]
  class n0 cond
  out4(["o_axis_tx_*"])
  out5(["其他"])
  in0 -->|"axis"| logic
  in0 -->|"axis"| n0
  in0 -->|"axis"| out4
  in1 -.->|"3 條訊號"| n0
  in1 -.->|"3 條訊號"| out4
  in1 -.->|"o_gated_enable"| out5
  logic -->|"axis"| n0
  logic -.->|"o_removed_data"| out5
  n0 -->|"axis"| out4
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_axis_reg` | `axis_reg` | if（REG） | [L389](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_remove.sv#L389-L392) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i_axis_rx_*（輸入）` | `本層邏輯` | axis | `i_axis_rx_tdata` |
| `i_axis_rx_*（輸入）` | `o_axis_tx_*（輸出）` | axis | `o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `i_axis_rx_*（輸入）` | `u_axis_reg` | axis | `tkeep`、`tlast`、`tuser`、`tvalid` |
| `其他（輸入）` | `o_axis_tx_*（輸出）` | 3 條訊號 | `o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tvalid` |
| `其他（輸入）` | `其他（輸出）` | o_gated_enable | `o_gated_enable` |
| `其他（輸入）` | `u_axis_reg` | 3 條訊號 | `tkeep`、`tlast`、`tvalid` |
| `u_axis_reg` | `o_axis_tx_*（輸出）` | axis | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |
| `本層邏輯` | `其他（輸出）` | o_removed_data | `o_removed_data` |
| `本層邏輯` | `u_axis_reg` | axis | `tdata` |

</details>
