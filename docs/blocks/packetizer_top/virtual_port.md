# `virtual_port`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/virtual_port.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv)（258 行）。上層：[`packetizer`](packetizer.md)（`vp_inst`）、[`packetizer_static`](packetizer_static.md)（`u_vp`）、[`packetizer_top`](README.md)（`bypass_vp`）。

一個 Virtual Port：依 `{select, commit}` 把 `din[select × VP_SIZE +: VP_SIZE]` 寫進 `axis_buffer`（雙時脈 FIFO，SIF → HIF），輸出端在 FIFO 還是 almost empty、又沒有 frame 結尾時先不放行，讓 `dp_pkt` 取資料時不會斷流。

```mermaid
flowchart LR
  in0(["din_*"])
  in1(["其他"])
  lg_wr{{"寫入選擇<br/>select・commit"}}
  lg_gate{{"輸出閘控<br/>almost empty・tlast_buffered"}}
  n0[["u_in_is_last_sync<br/>pulse_sync"]]
  n1[["axis_buffer<br/>axis_buffer"]]
  out6(["o_axis_*"])
  out7(["其他"])
  in0 -->|"axis"| lg_wr
  in1 -.->|"3 條訊號"| lg_wr
  lg_gate -->|"axis"| out6
  lg_wr -.->|"in_is_last"| n0
  lg_wr -->|"axis"| n1
  n0 -.->|"in_is_last_sync"| lg_gate
  n1 -.->|"fifo_aempty, fifo_full"| lg_gate
  n1 -->|"axis"| out6
  n1 -.->|"almost_full, is_empty"| out7
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_in_is_last_sync` | `pulse_sync` |  | [L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L198) | [pulse_sync](../lib/pulse_sync.md) |
| `axis_buffer` | `axis_buffer` |  | [L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L210-L220) | [axis_buffer](../lib/axis_buffer.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_buffer` | `其他（輸出）` | almost_full, is_empty | `almost_full`、`is_empty` |
| `其他（輸入）` | `寫入選擇` | 3 條訊號 | `ctrl`、`din`、`din_valid` |
| `din_*（輸入）` | `寫入選擇` | axis | `din_tlast` |
| `axis_buffer` | `輸出閘控` | fifo_aempty, fifo_full | `fifo_aempty`、`fifo_full` |
| `u_in_is_last_sync` | `輸出閘控` | in_is_last_sync | `in_is_last_sync` |
| `axis_buffer` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tlast`、`o_axis_tvalid` |
| `寫入選擇` | `axis_buffer` | axis | `din_tlast_r`、`vp_wr_data`、`wr_en` |
| `寫入選擇` | `u_in_is_last_sync` | in_is_last | `in_is_last` |
| `輸出閘控` | `o_axis_*（輸出）` | axis | `o_axis_tkeep`、`o_axis_tuser` |

</details>
