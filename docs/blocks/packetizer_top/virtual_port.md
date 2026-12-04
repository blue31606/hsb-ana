# `virtual_port`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/virtual_port.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv)（258 行）。上層：[`packetizer`](packetizer.md)（`vp_inst`）、[`packetizer_static`](packetizer_static.md)（`u_vp`）、[`packetizer_top`](README.md)（`bypass_vp`）。

```mermaid
flowchart LR
  in0(["din_*"])
  in1(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0[["u_in_is_last_sync<br/>pulse_sync"]]
  n1[["axis_buffer<br/>axis_buffer"]]
  out5(["o_axis_*"])
  out6(["其他"])
  in0 -->|"axis"| logic
  in1 -.->|"3 條訊號"| logic
  logic -.->|"in_is_last"| n0
  logic -->|"axis"| n1
  logic -->|"axis"| out5
  n0 -.->|"in_is_last_sync"| logic
  n1 -.->|"fifo_aempty, fifo_full"| logic
  n1 -->|"axis"| out5
  n1 -.->|"almost_full, is_empty"| out6
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_in_is_last_sync` | `pulse_sync` |  | [L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L198) | [pulse_sync](../lib/pulse_sync.md) |
| `axis_buffer` | `axis_buffer` |  | [L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L210-L220) | [axis_buffer](../lib/axis_buffer.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_buffer` | `其他（輸出）` | almost_full, is_empty | `almost_full`、`is_empty` |
| `其他（輸入）` | `本層邏輯` | 3 條訊號 | `ctrl`、`din`、`din_valid` |
| `din_*（輸入）` | `本層邏輯` | axis | `din_tlast` |
| `axis_buffer` | `本層邏輯` | fifo_aempty, fifo_full | `fifo_aempty`、`fifo_full` |
| `u_in_is_last_sync` | `本層邏輯` | in_is_last_sync | `in_is_last_sync` |
| `axis_buffer` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tlast`、`o_axis_tvalid` |
| `本層邏輯` | `axis_buffer` | axis | `din_tlast_r`、`vp_wr_data`、`wr_en` |
| `本層邏輯` | `u_in_is_last_sync` | in_is_last | `in_is_last` |
| `本層邏輯` | `o_axis_*（輸出）` | axis | `o_axis_tkeep`、`o_axis_tuser` |

</details>
