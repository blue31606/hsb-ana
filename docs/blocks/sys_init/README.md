# `sys_init`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；虛線框在 generate if / else 或 `ifdef 裡；`×N` 表示在 generate for 迴圈裡；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/sys_init/sys_init.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv)（108 行）。上層：[`HOLOLINK_top`](../README.md)（`u_sys_init`）。行為說明見 [boot_and_reset](../../modules/boot_and_reset.md)。

```mermaid
flowchart LR
  in0(["其他"])
  logic{{"本層邏輯<br/>always / assign"}}
  n0["u_reg_init<br/>m_apb_reg"]
  out3(["APB"])
  out4(["其他"])
  in0 -.->|"i_init"| logic
  in0 -.->|"init_addr, init_data"| n0
  logic -.->|"init_en"| n0
  logic -.->|"o_done"| out4
  n0 -.->|"init_done, init_err"| logic
  n0 -->|"APB"| out3
  classDef cond stroke-dasharray: 5 5
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_init` | `m_apb_reg` |  | [L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/sys_init.sv#L71-L74) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | i_init | `i_init` |
| `其他（輸入）` | `u_reg_init` | init_addr, init_data | `init_addr`、`init_data` |
| `u_reg_init` | `本層邏輯` | init_done, init_err | `init_done`、`init_err` |
| `u_reg_init` | `APB（輸出）` | APB | `o_apb_m2s` |
| `本層邏輯` | `u_reg_init` | init_en | `init_en` |
| `本層邏輯` | `其他（輸出）` | o_done | `o_done` |

</details>
