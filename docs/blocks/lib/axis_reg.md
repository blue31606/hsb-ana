# `axis_reg`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

原始碼：[`fpga/nv_hsb_ip/lib_axis/axis_reg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_reg.sv)（105 行）。上層：[`dp_pkt_hdr`](../dp_pkt_top/dp_pkt_hdr.md)（`u_axis_reg`）、[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_axis_reg`）、[`eth_pkt`](../eth_pkt/README.md)（`u_arb_axis_reg`、`u_ins_axis_reg`）、[`axis_arb`](axis_arb.md)（`u_in_axis_reg`、`u_in_axis_reg`）、[`axis_buffer`](axis_buffer.md)（`u_axis_reg`）、[`axis_hdr`](axis_hdr.md)（`u_axis_reg`）、[`axis_remove`](axis_remove.md)（`u_axis_reg`）、[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`ptp_axis_reg`）、[`roce_icrc`](roce_icrc.md)（`u_axis_reg_crc`、`u_axis_reg_ftr`）、[`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md)（`u_axis_in_reg`、`u_axis_reg`）、[`rx_parser`](../rx_parser/README.md)（`u_ls_axis_reg`）、[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`u_axis_reg`）。

## 細節：skid 機制

一級 AXIS 暫存。`SKID = 1`（預設）時有兩格：輸出暫存 `r` 卡住時，上游在同一拍已經送出的 beat 由 `sr` 接住，`tready` 下一拍才降下來，所以 `tready` 也是暫存器輸出，下游的 ready 不會一路組合傳到上游；`r` 送出時從 `sr` 補回，輸出沒有空拍。`SKID = 0` 時只有一格，`tready` 直接由下游 ready 組合而成。

[![skid 機制](axis_reg_skid.svg)](axis_reg_skid.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `i_axis_rx_*（輸入）` | `本層邏輯` | i_axis_rx_* | `i_axis_rx_tdata`、`i_axis_rx_tvalid` |
| `本層邏輯` | `o_axis_tx_*（輸出）` | o_axis_tx_* | `o_axis_tx_tdata`、`o_axis_tx_tvalid` |

</details>
