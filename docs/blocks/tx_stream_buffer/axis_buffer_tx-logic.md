# `axis_buffer_tx`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`tx_stream_buffer`](README.md) › [`axis_buffer_tx`](axis_buffer_tx.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_buffer_tx`](axis_buffer_tx.md)。

## 概要

TX 方向的封包緩衝控制（與 axis_buffer 類似但較簡化）。(1) `gbx_axis_tkcnt` 把 `tkeep` 壓成最後有效 byte 的索引存進 FIFO，讀出時 `reg_axis_tkeep` 還原。(2) 寫入端每寫完一個封包（FIFO 寫入的最後一拍）送一個 `in_pkt_done` 脈衝到讀出端；讀出端以 `pkt_cnt` 記錄 FIFO 中的完整封包數（收到加一、送完減一）。(3) `WAIT2SEND` 模式下只有 `pkt_cnt` 大於 0（或這拍剛收到一包）時 `clear_to_send` 才成立，確保整包到齊才送出，避免送到一半斷流；不啟用時永遠可送。`cdc_tvalid_hold` 在下游沒接受時把 `tvalid` 保持到下一拍。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_axis_in_gearbox` | `gbx_axis_tkeep` |
| ← | `u_pkt_cnt_sync` | `in_pkt_done_sync` |
| ← | `u_axis_reg` | `reg_axis_tkcnt` |
| → | `u_pkt_cnt_sync` | `in_pkt_done` |
| → | `u_axis_out_gearbox` | `reg_axis_tkeep` |

### 原始碼

**宣告**

```systemverilog
L96   logic                                 gbx_axis_tlast;
L97   logic   [CENTER_WIDTH-1:0]            gbx_axis_tdata;
L98   logic   [(CENTER_WIDTH/8)-1:0]        gbx_axis_tkeep;
L99   logic                                 gbx_axis_tvalid;
L100  logic   [W_USER-1:0]                  gbx_axis_tuser;
L101  logic                                 gbx_axis_tready;
L102  logic   [CENTER_KEEP_CNT_WIDTH-1:0]   gbx_axis_tkcnt;
L129  logic   [FIFO_DWIDTH-1:0]             fifo_din;
L130  logic   [FIFO_DWIDTH-1:0]             fifo_dout;
L131  logic                                 fifo_empty;
L132  logic                                 fifo_full;
L133  logic                                 fifo_rden;
L134  logic                                 fifo_afull;
L135  logic                                 fifo_aempty;
L136  logic                                 fifo_under;
L137  logic                                 fifo_over;
L138  logic   [FIFO_DEPTH_W-1:0]            fifo_wrcnt;
L139  logic   [FIFO_DEPTH_W-1:0]            fifo_rdcnt;
L141  logic                                 fifo_rdval;
L142  logic                                 fifo_wren;
L144  logic                                 cdc_axis_tlast;
L145  logic                                 w_cdc_axis_tlast;
L146  logic   [CENTER_WIDTH-1:0]            cdc_axis_tdata;
L147  logic                                 cdc_axis_tvalid;
L148  logic   [W_USER-1:0]                  cdc_axis_tuser;
L149  logic                                 cdc_axis_tready;
L150  logic   [CENTER_KEEP_CNT_WIDTH-1:0]   cdc_axis_tkcnt;
L151  logic                                 cdc_tvalid_hold;
L153  logic                                 in_pkt_done;
L257  logic  [$clog2(BUF_DEPTH/2)-1:0]      pkt_cnt;
L258  logic                                 clear_to_send;
L259  logic                                 out_pkt_done;
L260  logic                                 in_pkt_done_sync;
L261  logic                                 prefetch;
L300  logic                                 reg_axis_tlast;
L301  logic   [CENTER_WIDTH-1:0]            reg_axis_tdata;
L302  logic   [(CENTER_WIDTH/8)-1:0]        reg_axis_tkeep;
L303  logic   [CENTER_KEEP_CNT_WIDTH-1:0]   reg_axis_tkcnt;
L304  logic                                 reg_axis_tvalid;
L305  logic   [W_USER-1:0]                  reg_axis_tuser;
L306  logic                                 reg_axis_tready;
L328  logic   [OUT_DWIDTH-1:0]            w_axis_tx_tdata;
L329  logic                               w_axis_tx_tlast;
L330  logic   [W_USER-1:0]                w_axis_tx_tuser;
L331  logic   [(OUT_DWIDTH/8)-1:0]        w_axis_tx_tkeep;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv)）

```systemverilog
L211      assign fifo_rdcnt  = fifo_wrcnt;

L215  assign o_buffer_full    = fifo_full;

L216  assign o_buffer_empty   = fifo_empty;

L217  assign o_buffer_afull   = fifo_afull;

L218  assign o_buffer_aempty  = fifo_aempty;

L219  assign o_buffer_wrcnt   = fifo_wrcnt;

L220  assign o_buffer_rdcnt   = fifo_rdcnt;

L221  assign o_buffer_over    = fifo_over;

L222  assign o_buffer_under   = fifo_under;

L225  always_comb begin
L226    gbx_axis_tkcnt = '0;
L227    for (i=0;i<(CENTER_WIDTH/8);i=i+1) begin
L228      if (gbx_axis_tkeep[i]) begin
L229        gbx_axis_tkcnt = i;
L230      end
L231    end
L232  end

L234  assign fifo_din = {gbx_axis_tlast, gbx_axis_tkcnt, gbx_axis_tdata,gbx_axis_tuser};

L235  assign {w_cdc_axis_tlast, cdc_axis_tkcnt, cdc_axis_tdata,cdc_axis_tuser} = fifo_dout;

L236  assign cdc_axis_tlast = (w_cdc_axis_tlast && cdc_axis_tvalid);

L237  assign cdc_axis_tvalid = (fifo_rdval || cdc_tvalid_hold);

L238  assign fifo_wren = gbx_axis_tvalid && gbx_axis_tready;

L241  always_ff @(posedge in_clk) begin
L242    if (in_rst) begin
L243      in_pkt_done          <= '0;
L244      gbx_axis_tready      <= '0;
L245    end
L246    else begin
L247      in_pkt_done     <= fifo_wren && fifo_din[$left(fifo_din)];
L248      gbx_axis_tready <= 1'b1; //!fifo_afull;
L249    end
L250  end

L264  always_ff @(posedge out_clk) begin
L265    if (out_rst) begin
L266      pkt_cnt                 <= 'b0;
L267      cdc_tvalid_hold         <= '0;
L268      clear_to_send           <= '0;
L269    end
L270    else begin
L271      pkt_cnt              <= pkt_cnt + in_pkt_done_sync - out_pkt_done;
L272      cdc_tvalid_hold      <= cdc_axis_tvalid && !cdc_axis_tready; // Hold tvalid on next cycle
L273      clear_to_send        <= !WAIT2SEND      ? 1'b1                                :
L274                              (pkt_cnt == '0) ? (in_pkt_done_sync && !out_pkt_done) :
L275                              (pkt_cnt =='d1) ? !(!in_pkt_done_sync && out_pkt_done):
L276                                               1'b1;
L277    end
L278  end

L292  assign out_pkt_done    = cdc_axis_tvalid && cdc_axis_tlast && cdc_axis_tready;

L293  assign fifo_rden       = !fifo_empty && clear_to_send && prefetch && ((WAIT2SEND) ? !out_pkt_done : '1);

L294  assign prefetch        = (!cdc_tvalid_hold && !cdc_axis_tvalid) || cdc_axis_tready;

L355  always_comb begin
L356    reg_axis_tkeep = '0;
L357    for (j=0;j<(CENTER_WIDTH/8);j=j+1) begin
L358      if (j<=reg_axis_tkcnt) begin
L359        reg_axis_tkeep[j] = 1'b1;
L360      end
L361    end
L362  end

L366  assign o_axis_tx_tdata = o_axis_tx_tvalid ? w_axis_tx_tdata : '0;

L367  assign o_axis_tx_tlast = o_axis_tx_tvalid ? w_axis_tx_tlast : '0;

L368  assign o_axis_tx_tuser = o_axis_tx_tvalid ? w_axis_tx_tuser : '0;

L369  assign o_axis_tx_tkeep = o_axis_tx_tvalid ? w_axis_tx_tkeep : '0;
```

行號連結：[L211](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L211-L211)、[L215](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L215-L215)、[L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L216-L216)、[L217](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L217-L217)、[L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L218-L218)、[L219](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L219-L219)、[L220](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L220-L220)、[L221](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L221-L221)、[L222](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L222-L222)、[L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L225-L232)、[L234](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L234-L234)、[L235](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L235-L235)、[L236](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L236-L236)、[L237](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L237-L237)、[L238](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L238-L238)、[L241](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L241-L250)、[L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L264-L278)、[L292](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L292-L292)、[L293](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L293-L293)、[L294](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L294-L294)、[L355](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L355-L362)、[L366](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L366-L366)、[L367](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L367-L367)、[L368](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L368-L368)、[L369](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sensor_tx/axis_buffer_tx.sv#L369-L369)

</details>
