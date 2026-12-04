# `dp_pkt_ts`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv)（203 行）。上層：[`dp_pkt_top`](README.md)（`u_dp_pkt_ts`）。行為說明見 [lib](../../modules/lib.md)。

```mermaid
flowchart LR
  in0(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0["u_reg_fifo<br/>reg_fifo"]
  n1["u_priority_arb<br/>priority_arb"]
  n2["u_dp_ram<br/>dp_ram"]
  out5(["其他"])
  in0 -.->|"i_ram_rd"| logic
  in0 -.->|"i_ptp, i_req"| n0
  in0 -.->|"i_ptp_sel"| n2
  logic -.->|"fifo_rd"| n0
  logic -.->|"arb_req"| n1
  logic -.->|"4 條訊號"| n2
  n0 -.->|"fifo_dval, fifo_empty"| logic
  n0 -.->|"ptp"| n2
  n1 -.->|"gnt"| logic
  n2 -.->|"o_ptp"| out5
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_fifo` | `reg_fifo` |  | [L50](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L50-L53) |  |
| `u_priority_arb` | `priority_arb` |  | [L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L119-L121) |  |
| `u_dp_ram` | `dp_ram` |  | [L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L177-L183) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_fifo` | `u_dp_ram` | ptp | `ptp` |
| `u_reg_fifo` | `本層邏輯` | fifo_dval, fifo_empty | `fifo_dval`、`fifo_empty` |
| `u_priority_arb` | `本層邏輯` | gnt | `gnt` |
| `其他（輸入）` | `u_reg_fifo` | i_ptp, i_req | `i_ptp`、`i_req` |
| `其他（輸入）` | `u_dp_ram` | i_ptp_sel | `i_ptp_sel` |
| `其他（輸入）` | `本層邏輯` | i_ram_rd | `i_ram_rd` |
| `u_dp_ram` | `其他（輸出）` | o_ptp | `o_ptp` |
| `本層邏輯` | `u_priority_arb` | arb_req | `arb_req` |
| `本層邏輯` | `u_reg_fifo` | fifo_rd | `fifo_rd` |
| `本層邏輯` | `u_dp_ram` | 4 條訊號 | `lsb_rd`、`lsb_wr`、`ram_wr`、`ram_wr_addr` |

</details>
