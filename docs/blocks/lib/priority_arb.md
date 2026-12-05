# `priority_arb`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/misc/priority_arb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/priority_arb.sv)（93 行）。上層：[`ctrl_bus_evt_fsm`](../rx_ls_parser/ctrl_bus_evt_fsm.md)（`u_priority_arb`）、[`dp_pkt_ts`](../dp_pkt_top/dp_pkt_ts.md)（`u_priority_arb`）、[`axis_arb`](axis_arb.md)（`axis_arb`）。

## 細節：grant 規則

與 `rrarb` 同樣的 lock 規則，挑新的時取 index 最小的 req。

[![grant 規則](arb_lock.svg)](arb_lock.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | idle、req | `idle`、`req` |
| `本層邏輯` | `其他（輸出）` | gnt | `gnt` |

</details>
