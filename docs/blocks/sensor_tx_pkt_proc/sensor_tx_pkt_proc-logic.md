# `sensor_tx_pkt_proc`：demux

位置：[`HOLOLINK_top`](../README.md) › [`sensor_tx_pkt_proc`](README.md) › **demux**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形），QP[8:1] == i + 1。回到模組頁：[`sensor_tx_pkt_proc`](README.md)。

## 概要

依 BTH 的目的 QP 分流：`QP[8:1] == i + 1` 的封包送往第 i 個感測器 TX。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `stx_axis_drop_tail` | `raw_axis_tdata`、`raw_axis_tkeep`、`raw_axis_tlast`、`raw_axis_tuser`、`raw_axis_tvalid` |
| → | `o_axis_*（輸出埠）` | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |

### 原始碼

**宣告**

```systemverilog
L59   logic   [  NUM_HOST-1:0]           drp_axis_tvalid           ;
L60   logic   [AXI_DWIDTH-1:0]           drp_axis_tdata  [NUM_HOST];
L61   logic   [  NUM_HOST-1:0]           drp_axis_tlast            ;
L62   logic   [DEST_USER_WIDTH-1:0]      drp_axis_tuser  [NUM_HOST];
L63   logic   [KEEP_WIDTH-1:0]           drp_axis_tkeep  [NUM_HOST];
L65   logic   [  NUM_HOST-1:0]           raw_axis_tvalid           ;
L66   logic   [AXI_DWIDTH-1:0]           raw_axis_tdata  [NUM_HOST];
L67   logic   [  NUM_HOST-1:0]           raw_axis_tlast            ;
L68   logic   [DEST_USER_WIDTH-1:0]      raw_axis_tuser  [NUM_HOST];
L69   logic   [KEEP_WIDTH-1:0]           raw_axis_tkeep  [NUM_HOST];
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv)）

```systemverilog
L129      always_comb begin
L130        o_axis_tvalid [i] = '0;
L131        o_axis_tdata  [i] = '0;
L132        o_axis_tlast  [i] = '0;
L133        o_axis_tuser  [i] = '0;
L134        o_axis_tkeep  [i] = '0;
L135        for (int j=0; j<NUM_HOST; j=j+1) begin
L136          if ((raw_axis_tuser[j] == (i+1)) && raw_axis_tvalid[j]) begin
L137            o_axis_tvalid [i] = raw_axis_tvalid [j];
L138            o_axis_tdata  [i] = raw_axis_tdata  [j];
L139            o_axis_tlast  [i] = raw_axis_tlast  [j];
L140            o_axis_tuser  [i] = '0;
L141            o_axis_tkeep  [i] = raw_axis_tkeep  [j];
L142          end
L143        end
L144      end
```

行號連結：[L129](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/sensor_tx_pkt_proc.sv#L129-L144)

</details>
