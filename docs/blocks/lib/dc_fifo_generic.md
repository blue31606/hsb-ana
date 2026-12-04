# `dc_fifo_generic`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/misc/dc_fifo_generic.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv)（399 行）。上層：[`dc_fifo_stub`](dc_fifo_stub.md)（`u_dc_fifo`）。行為說明見 [lib](../../modules/lib.md)。

```mermaid
flowchart LR
  in0(["其他"])
  lg_logic{{"本層邏輯"}}
  subgraph sg0["if RST_SYNC == #quot; #quot;"]
    n0[["u_cdc_reset_handshake<br/>cdc_reset_handshake"]]
    n1["rd_ptr_sync_inst<br/>data_sync"]
    n2["wr_ptr_sync_inst<br/>data_sync"]
  end
  subgraph sg1["else"]
    n3["rd_ptr_sync_inst<br/>data_sync"]
    n4["wr_ptr_sync_inst<br/>data_sync"]
  end
  out7(["其他"])
  in0 -.->|"din"| lg_logic
  in0 -.->|"over, under"| out7
  lg_logic -.->|"rd_gray"| n1
  lg_logic -.->|"wr_gray"| n2
  lg_logic -.->|"rd_gray"| n3
  lg_logic -.->|"wr_gray"| n4
  lg_logic -.->|"8 條訊號"| out7
  n0 -.->|"rd_init_done, wr_init_done"| lg_logic
  n1 -.->|"rd_gray_wrsync"| lg_logic
  n2 -.->|"wr_gray_rdsync"| lg_logic
  n3 -.->|"rd_gray_wrsync"| lg_logic
  n4 -.->|"wr_gray_rdsync"| lg_logic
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
