# `reset_gen`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/reset_gen/reset_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv)（114 行）。上層：[`HOLOLINK_top`](../README.md)（`u_rst_gen`）。行為說明見 [boot_and_reset](../../modules/boot_and_reset.md)。

```mermaid
flowchart LR
  n0["u_apb_rst<br/>reset_sync"]
  n1["u_hif_rst<br/>reset_sync"]
  n4["u_ptp_rst<br/>reset_sync"]
  subgraph sg0["if NUM_SENSOR_RX #gt; 0"]
    subgraph sg1["gen_sif_rx_rst × NUM_SENSOR_RX"]
      n2["u_sif_rx_rst<br/>reset_sync"]
    end
  end
  subgraph sg2["if NUM_SENSOR_TX #gt; 0"]
    subgraph sg3["gen_sif_tx_rst × NUM_SENSOR_TX"]
      n3["u_sif_tx_rst<br/>reset_sync"]
    end
  end
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_apb_rst` | `reset_sync` |  | [L37](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L37) |  |
| `u_hif_rst` | `reset_sync` |  | [L49](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L49) |  |
| `u_sif_rx_rst` | `reset_sync` | if（NUM_SENSOR_RX > 0）；for `gen_sif_rx_rst`（i<NUM_SENSOR_RX） | [L64](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L64) |  |
| `u_sif_tx_rst` | `reset_sync` | if（NUM_SENSOR_TX > 0）；for `gen_sif_tx_rst`（i<NUM_SENSOR_TX） | [L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L84) |  |
| `u_ptp_rst` | `reset_sync` |  | [L101](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/reset_gen/reset_gen.sv#L101) |  |
