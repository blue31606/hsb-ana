# `axis_reg`

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › **`axis_reg`**（`u_ls_axis_reg`）

## 功能綜觀

**一級 AXIS 暫存（register slice），可選擇有無 skid buffer：有 skid 時 `tready` 也被暫存，切斷前後兩級的組合路徑。**

## 方塊圖

[![axis_reg block view](axis_reg.svg)](axis_reg.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

各機制的說明頁：

- [Skid buffer 暫存](axis_reg-skid.md)：一級 AXIS 暫存。

**AXI-Stream 暫存級，`SKID` 參數決定是否帶 skid buffer。** `load`（下游 ready 或輸出暫存器是空的）時把輸入載入輸出暫存器 `r_axis_*`；下游不 ready 而上游又送來一拍時，若有 skid，就把這一拍存進 `sr_axis_*`、`skid` 設 1、對上游的 ready 拉低；之後一能載入就先送 skid 裡的那拍。如此 ready 在上下游間也被打斷一拍，時序路徑不會穿過整條管線，又不丟資料。機制說明見 [Skid buffer 暫存](../lib/axis_reg-skid.md)。

## 相關

被誰使用：[`dp_pkt_hdr`](../dp_pkt_top/dp_pkt_hdr.md)（`u_axis_reg`）；[`dp_pkt_top`](../dp_pkt_top/README.md)（`u_axis_reg`）；[`eth_pkt`](../eth_pkt/README.md)（`u_arb_axis_reg`、`u_ins_axis_reg`）；[`axis_arb`](axis_arb.md)（`u_in_axis_reg`、`u_in_axis_reg`）；[`axis_buffer`](axis_buffer.md)（`u_axis_reg`）；[`axis_hdr`](axis_hdr.md)（`u_axis_reg`）；[`axis_remove`](axis_remove.md)（`u_axis_reg`）；[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`ptp_axis_reg`）；[`roce_icrc`](roce_icrc.md)（`u_axis_reg_crc`、`u_axis_reg_ftr`）；[`arp_ping_pkt_proc`](../rx_ls_parser/arp_ping_pkt_proc.md)（`u_axis_in_reg`、`u_axis_reg`）；[`rx_parser`](../rx_parser/README.md)（`u_ls_axis_reg`）；[`axis_buffer_tx`](../tx_stream_buffer/axis_buffer_tx.md)（`u_axis_reg`）
