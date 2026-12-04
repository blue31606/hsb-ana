# `dc_fifo_stub`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/misc/dc_fifo_stub.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv)（89 行）。上層：[`axis_buffer`](axis_buffer.md)（`axis_buffer_cdc`、`latency_buffer`）、[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`axis_buffer_cdc`）。行為說明見 [lib](../../modules/lib.md)。

```mermaid
flowchart LR
  in0(["其他"])
  n0[["u_dc_fifo<br/>dc_fifo_generic"]]
  out2(["其他"])
  in0 -.->|"3 條訊號"| n0
  n0 -.->|"10 條訊號"| out2
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_dc_fifo` | `dc_fifo_generic` |  | [L52](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_stub.sv#L52-L58) | [dc_fifo_generic](dc_fifo_generic.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_dc_fifo` | `其他（輸出）` | 10 條訊號 | `aempty`、`afull`、`empty`、`full`、`over`、`rdcount`、`rddout`、`rdval` …（共 10） |
| `其他（輸入）` | `u_dc_fifo` | 3 條訊號 | `rden`、`wrdin`、`wren` |

</details>
