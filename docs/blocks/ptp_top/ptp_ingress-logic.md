# `ptp_ingress`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`ptp_ingress`](ptp_ingress.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`ptp_ingress`](ptp_ingress.md)。

## 概要

PTP 收進路徑：`axis_to_ptp` 把收到的 PTP 封包收成一個寬向量 `ptp_ingress_data`，這裡把它按 byte 拆成陣列 `o_ptp_ingress_data` 給後續解析。`ptp_done` 固定為 1，表示使用端隨時可接收，向量不會卡住。每收到一個 PTP 訊息（`ptp_ingress_vld`）時把該封包的 `tuser`（時間戳相關旗標）鎖存，輸出成 `o_inp_axis_tuser`。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `axis_to_ptp` | `axis_busy`、`ptp_ingress_data` |
| ← | `ptp_axis_reg` | `ptp_axis_reg_tuser` |
| → | `o_inp_axis_*（輸出埠）` | `o_inp_axis_tuser` |
| → | `其他（輸出埠）` | `o_ptp_ingress_data` |
| → | `axis_to_ptp` | `ptp_done` |

### 原始碼

**宣告**

```systemverilog
L51   logic [        AXI_DWIDTH-1:0] inp_axis_tdata;
L52   logic [    (AXI_DWIDTH/8)-1:0] inp_axis_tkeep;
L53   logic                          inp_axis_tvalid;
L54   logic [            W_USER-1:0] inp_axis_tuser;
L55   logic                          inp_axis_tlast;
L56   logic                          inp_axis_tready;
L58   logic [        AXI_DWIDTH-1:0] cdc_axis_tdata;
L59   logic [    (AXI_DWIDTH/8)-1:0] cdc_axis_tkeep;
L60   logic                          cdc_axis_tvalid;
L61   logic [            W_USER-1:0] cdc_axis_tuser;
L62   logic                          cdc_axis_tlast;
L63   logic                          cdc_axis_tready;
L65   logic [        AXI_DWIDTH-1:0] drp_axis_tdata;
L66   logic [    (AXI_DWIDTH/8)-1:0] drp_axis_tkeep;
L67   logic                          drp_axis_tvalid;
L68   logic [            W_USER-1:0] drp_axis_tuser;
L69   logic                          drp_axis_tlast;
L70   logic                          drp_axis_tready;
L72   logic [        AXI_DWIDTH-1:0] ptp_axis_reg_tdata;
L73   logic [    (AXI_DWIDTH/8)-1:0] ptp_axis_reg_tkeep;
L74   logic                          ptp_axis_reg_tvalid;
L75   logic [            W_USER-1:0] ptp_axis_reg_tuser;
L76   logic                          ptp_axis_reg_tlast;
L77   logic                          ptp_axis_reg_tready;
L79   logic                          axis_busy;
L80   logic [ PTP_INGRESS_WIDTH-1:0] ptp_ingress_data;
L81   logic [                   7:0] ptp_ingress_byte [PTP_INGRESS_WIDTH/8];
L82   logic                          ptp_ingress_vld;
L83   logic                          ptp_done;
L185  logic [ W_USER-1:0] axis_tuser;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv)）

```systemverilog
L85   assign o_axis_tready    = inp_axis_tready;

L86   assign inp_axis_tdata   = i_axis_tdata;

L87   assign inp_axis_tkeep   = i_axis_tkeep;

L88   assign inp_axis_tvalid  = i_axis_tvalid;

L89   assign inp_axis_tuser   = i_axis_tuser;

L90   assign inp_axis_tlast   = i_axis_tlast;

L175  always_comb begin
L176    for (int i=0; i<PTP_INGRESS_WIDTH/8; i++) begin
L177      ptp_ingress_byte [i] = ptp_ingress_data[(i*8)+:8];
L178    end
L179  end

L181  assign o_ptp_ingress_data = ptp_ingress_byte;

L182  assign o_ptp_ingress_vld  = ptp_ingress_vld;

L183  assign ptp_done   = 1'b1;

L187  always_ff @(posedge i_pclk) begin
L188    if (i_prst) begin
L189      axis_tuser <= 'd0;
L190    end
L191    else begin
L192      if (ptp_ingress_vld) begin
L193        axis_tuser <= ptp_axis_reg_tuser;
L194      end
L195    end
L196  end

L198  assign o_inp_axis_tuser = axis_tuser;
```

行號連結：[L85](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L85-L85)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L86-L86)、[L87](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L87-L87)、[L88](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L88-L88)、[L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L89-L89)、[L90](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L90-L90)、[L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L175-L179)、[L181](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L181-L181)、[L182](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L182-L182)、[L183](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L183-L183)、[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L187-L196)、[L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_ingress.sv#L198-L198)

</details>
