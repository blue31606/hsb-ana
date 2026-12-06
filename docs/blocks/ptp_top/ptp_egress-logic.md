# `ptp_egress`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`ptp_egress`](ptp_egress.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`ptp_egress`](ptp_egress.md)。

## 概要

PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0），下游的 `tready` 回接給內部，`o_ptp_egress_busy` 取自封包產生器的 busy。實際組封包的邏輯在 `vec_to_axis` 子模組裡。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `o_axis_*（輸出埠）` | `o_axis_tuser` |

### 原始碼

**宣告**

```systemverilog
L47   logic                      axis_is_busy;
L49   logic [AXI_DWIDTH-1:0]     ptp_tx_axis_tdata;
L50   logic [(AXI_DWIDTH/8)-1:0] ptp_tx_axis_tkeep;
L51   logic                      ptp_tx_axis_tvalid;
L52   logic                      ptp_tx_axis_tlast;
L53   logic                      ptp_tx_axis_tready;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv)）

```systemverilog
L76   assign o_axis_tvalid = ptp_tx_axis_tvalid;

L77   assign o_axis_tdata  = ptp_tx_axis_tdata;

L78   assign o_axis_tlast  = ptp_tx_axis_tlast;

L79   assign o_axis_tuser  = 'd0;

L80   assign o_axis_tkeep  = ptp_tx_axis_tkeep;

L83   assign ptp_tx_axis_tready = i_axis_tready;

L84   assign o_ptp_egress_busy = axis_is_busy;
```

行號連結：[L76](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L76-L76)、[L77](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L77-L77)、[L78](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L78-L78)、[L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L79-L79)、[L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L80-L80)、[L83](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L83-L83)、[L84](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_egress.sv#L84-L84)

</details>
