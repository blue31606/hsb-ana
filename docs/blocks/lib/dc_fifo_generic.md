# `dc_fifo_generic`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/misc/dc_fifo_generic.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv)（399 行）。上層：[`dc_fifo_stub`](dc_fifo_stub.md)（`u_dc_fifo`）。行為說明見 [lib](../../modules/lib.md)。

```mermaid
flowchart LR
  in0(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0[["u_cdc_reset_handshake<br/>cdc_reset_handshake"]]
  class n0 cond
  n1["rd_ptr_sync_inst<br/>data_sync"]
  class n1 cond
  n2["wr_ptr_sync_inst<br/>data_sync"]
  class n2 cond
  n3["rd_ptr_sync_inst<br/>data_sync"]
  class n3 cond
  n4["wr_ptr_sync_inst<br/>data_sync"]
  class n4 cond
  out7(["其他"])
  in0 -.->|"din"| logic
  in0 -.->|"over, under"| out7
  logic -.->|"rd_gray"| n1
  logic -.->|"wr_gray"| n2
  logic -.->|"rd_gray"| n3
  logic -.->|"wr_gray"| n4
  logic -.->|"8 條訊號"| out7
  n0 -.->|"rd_init_done, wr_init_done"| logic
  n1 -.->|"rd_gray_wrsync"| logic
  n2 -.->|"wr_gray_rdsync"| logic
  n3 -.->|"rd_gray_wrsync"| logic
  n4 -.->|"wr_gray_rdsync"| logic
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_cdc_reset_handshake` | `cdc_reset_handshake` | if（RST_SYNC == " "） | [L74](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L74) | [cdc_reset_handshake](cdc_reset_handshake.md) |
| `rd_ptr_sync_inst` | `data_sync` | if（RST_SYNC == " "） | [L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L209-L213) |  |
| `wr_ptr_sync_inst` | `data_sync` | if（RST_SYNC == " "） | [L220](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L220-L224) |  |
| `rd_ptr_sync_inst` | `data_sync` | else | [L232](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L232-L236) |  |
| `wr_ptr_sync_inst` | `data_sync` | else | [L243](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L243-L247) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | din | `din` |
| `其他（輸入）` | `其他（輸出）` | over, under | `over`、`under` |
| `rd_ptr_sync_inst` | `本層邏輯` | rd_gray_wrsync | `rd_gray_wrsync` |
| `rd_ptr_sync_inst` | `本層邏輯` | rd_gray_wrsync | `rd_gray_wrsync` |
| `u_cdc_reset_handshake` | `本層邏輯` | rd_init_done, wr_init_done | `rd_init_done`、`wr_init_done` |
| `wr_ptr_sync_inst` | `本層邏輯` | wr_gray_rdsync | `wr_gray_rdsync` |
| `wr_ptr_sync_inst` | `本層邏輯` | wr_gray_rdsync | `wr_gray_rdsync` |
| `本層邏輯` | `其他（輸出）` | 8 條訊號 | `aempty`、`afull`、`dout`、`dval`、`empty`、`full`、`rdcount`、`wrcount` |
| `本層邏輯` | `rd_ptr_sync_inst` | rd_gray | `rd_gray` |
| `本層邏輯` | `rd_ptr_sync_inst` | rd_gray | `rd_gray` |
| `本層邏輯` | `wr_ptr_sync_inst` | wr_gray | `wr_gray` |
| `本層邏輯` | `wr_ptr_sync_inst` | wr_gray | `wr_gray` |

</details>
