# `cdc_reset_handshake`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv)（142 行）。上層：[`dc_fifo_generic`](dc_fifo_generic.md)（`u_cdc_reset_handshake`）、[`pulse_sync`](pulse_sync.md)（`u_cdc_reset_handshake`）。行為說明見 [lib](../../modules/lib.md)。

```mermaid
flowchart LR
  lg_logic{{"本層邏輯"}}
  n0["dst_ack_to_src_sync<br/>data_sync"]
  n1["dst_ready_to_src_sync<br/>data_sync"]
  n2["src_ready_to_dst_sync<br/>data_sync"]
  out4(["其他"])
  lg_logic -.->|"dest_ack"| n0
  lg_logic -.->|"dest_ready"| n1
  lg_logic -.->|"src_ready"| n2
  lg_logic -.->|"o_dst_init_done"| out4
  n0 -.->|"dest_ack_sync"| lg_logic
  n1 -.->|"o_src_init_done"| out4
  n2 -.->|"src_ready_sync"| lg_logic
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `dst_ack_to_src_sync` | `data_sync` |  | [L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L62-L66) |  |
| `dst_ready_to_src_sync` | `data_sync` |  | [L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L73-L77) |  |
| `src_ready_to_dst_sync` | `data_sync` |  | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L109-L113) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `dst_ack_to_src_sync` | `本層邏輯` | dest_ack_sync | `dest_ack_sync` |
| `dst_ready_to_src_sync` | `其他（輸出）` | o_src_init_done | `o_src_init_done` |
| `src_ready_to_dst_sync` | `本層邏輯` | src_ready_sync | `src_ready_sync` |
| `本層邏輯` | `dst_ack_to_src_sync` | dest_ack | `dest_ack` |
| `本層邏輯` | `dst_ready_to_src_sync` | dest_ready | `dest_ready` |
| `本層邏輯` | `其他（輸出）` | o_dst_init_done | `o_dst_init_done` |
| `本層邏輯` | `src_ready_to_dst_sync` | src_ready | `src_ready` |

</details>
