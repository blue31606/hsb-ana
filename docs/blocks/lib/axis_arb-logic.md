# `axis_arb`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_arb`](axis_arb.md)。

## 概要

`pkt_active` 記住「目前得到授權的輸入正在送一個封包」：授權輸入（`gnt_idx`）有 `tvalid` 就設 1，看到同一輸入的 `tlast` 就清 0。這個旗標送回仲裁器（rrarb / priority_arb）當 idle 的反相，讓授權在封包中途不會被換掉——仲裁以封包為單位，而不是以 beat 為單位。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `axis_arb` | `pkt_active` |
| → | `axis_arb` | `pkt_active` |

### 原始碼

**宣告**

```systemverilog
L52   logic  [N_INPT-1:0]   r_axis_tvalid;
L53   logic  [N_INPT-1:0]   r_axis_tlast;
L54   logic  [W_DATA-1:0]   r_axis_tdata  [N_INPT];
L55   logic  [W_KEEP-1:0]   r_axis_tkeep  [N_INPT];
L56   logic  [W_USER-1:0]   r_axis_tuser  [N_INPT];
L57   logic  [N_INPT-1:0]   r_axis_tready;
L91   logic                    arb_axis_tready;
L93   logic [N_INPT-1:0]       w_axis_tready;
L94   logic [W_INDX-1:0]       gnt_idx;
L95   logic                    pkt_active;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv)）

```systemverilog
L77         assign r_axis_tvalid [i]  = i_axis_tvalid [i];

L78         assign r_axis_tlast  [i]  = i_axis_tlast  [i];

L79         assign r_axis_tdata  [i]  = i_axis_tdata  [i];

L80         assign r_axis_tkeep  [i]  = i_axis_tkeep  [i];

L81         assign r_axis_tuser  [i]  = i_axis_tuser  [i];

L82         assign o_axis_tready [i]  = r_axis_tready [i];

L98   always_ff @(posedge i_clk) begin
L99     if (i_rst) begin
L100      pkt_active                  <= 1'b0;
L101    end
L102    else begin
L103      if (r_axis_tvalid[gnt_idx]) begin
L104        if (r_axis_tlast[gnt_idx]) begin
L105          pkt_active              <= 1'b0;
L106        end
L107        else begin
L108          pkt_active              <= 1'b1;
L109        end
L110      end
L111    end
L112  end

L140      always_comb begin
L141        gnt_idx = '0;
L142        for (j=0;j<N_INPT;j=j+1) begin
L143          if (w_axis_tready[j]) begin
L144            gnt_idx = j;
L145          end
L146        end
L147      end

L153  assign r_axis_tready = (arb_axis_tready) ? w_axis_tready : '0;
```

行號連結：[L77](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L77-L77)、[L78](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L78-L78)、[L79](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L79-L79)、[L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L80-L80)、[L81](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L81-L81)、[L82](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L82-L82)、[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L98-L112)、[L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L140-L147)、[L153](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_arb.sv#L153-L153)

</details>
