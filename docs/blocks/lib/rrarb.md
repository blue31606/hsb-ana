# `rrarb`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/misc/rrarb.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv)（252 行）。上層：[`dp_pkt_top`](../dp_pkt_top/README.md)（`axis_sif_arb`）、[`axis_arb`](axis_arb.md)（`axis_arb`）、[`bridge_pkt_proc`](../bridge_pkt_proc/README.md)（`u_rrarb_host`、`u_rrarb_sensor`）、[`routing_table`](../routing_table/README.md)（`u_rrarb_host`、`u_rrarb_sensor`）。行為說明見 [bridge](../../modules/bridge.md)。

## 細節：grant 規則

上一拍的持有者 req 還在就繼續給它；不在且 `idle` 時才挑新的：round-robin 從 `ptr` 起找第一個 req（8 個一組分層搜尋），`ptr` 移到這次 grant 的下一個。何時算 `idle` 由使用端決定。

[![grant 規則](arb_lock.svg)](arb_lock.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | idle、req | `idle`、`req` |
| `本層邏輯` | `其他（輸出）` | gnt、gnt_idx | `gnt`、`gnt_idx` |

</details>
