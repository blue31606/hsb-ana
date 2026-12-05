# `rrarb`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › [`rrarb`](rrarb.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](rrarb-logic.svg)](rrarb-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `idle`、`req` |
| → | `其他（輸出埠）` | `gnt`、`gnt_idx` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv)）：

```systemverilog
L118  always_ff @(posedge clk) begin
L119    if (rst) begin
L120      gnt_d1         <= '0;
L121      gnt_idx_d1     <= '0;
L122      ptr            <= '0;
L123      ptr_group      <= '0;
L124      ptr_local_mask <= '1;
L125    end
L126    else begin
L127      gnt_d1         <= gnt;
L128      gnt_idx_d1     <= gnt_idx;
L129      if (idle && update_valid) begin
L130        ptr            <= next_ptr;
L131        ptr_group      <= next_ptr_group;
L132        ptr_local_mask <= next_ptr_local_mask;
L133      end
L134    end
L135  end

L137  always_comb begin : comb_gnt
L138    lock = ((|(gnt_d1 & req)) || (STICKY_EN && !idle));
L139    gnt  = lock          ? gnt_d1                  : // Is still asserted or no new grant for Idle
L140           !idle         ? '0                      : // Is not still asserted and is not idle
L141                           gnt_pad[0+:WIDTH]       ; // Flat-equivalent grouped round-robin grant
L142    gnt_idx = lock       ? gnt_idx_d1              :
L143              !idle      ? '0                      :
L144                           win_idx                 ;
L145  end

L147  always_comb begin
L148    req_pad          = '0;
L149    req_pad[0+:WIDTH] = req;
L150  
L151    ptr_hi_req       = '0;
L152    ptr_lo_req       = '0;
L153    ptr_hi_gnt       = '0;
L154    ptr_lo_gnt       = '0;
L155    ptr_hi_idx       = '0;
L156    ptr_lo_idx       = '0;
L157    ptr_hi_valid     = '0;
L158    ptr_lo_valid     = '0;
L159    group_after_ptr  = '0;
L160    group_before_ptr = '0;
L161    after_group_idx  = '0;
L162    before_group_idx = '0;
L163    after_group_valid  = '0;
L164    before_group_valid = '0;
L165    win_local_gnt    = '0;
L166    win_local_idx    = '0;
L167    win_group_idx    = '0;
L168    win_valid        = '0;
L169    gnt_pad          = '0;
L170  
L171    for (int g=0;g<N_GROUP;g=g+1) begin
L172      group_req[g]   = req_pad[g*GROUP_SIZE+:GROUP_SIZE];
L173      {group_valid[g],group_idx[g],group_gnt[g]} = enc_local(group_req[g]);
L174      group_after_ptr[g]  = group_valid[g] && (g > ptr_group);
L175      group_before_ptr[g] = group_valid[g] && (g < ptr_group);
L176    end
L177  
L178    ptr_hi_req = group_req[ptr_group] & ptr_local_mask;
L179    ptr_lo_req = group_req[ptr_group] & ~ptr_local_mask;
L180    {ptr_hi_valid,ptr_hi_idx,ptr_hi_gnt} = enc_local(ptr_hi_req);
L181    {ptr_lo_valid,ptr_lo_idx,ptr_lo_gnt} = enc_local(ptr_lo_req);
L182    {after_group_valid,after_group_idx} = enc_group(group_after_ptr);
L183    {before_group_valid,before_group_idx} = enc_group(group_before_ptr);
L184  
L185    if (ptr_hi_valid) begin
L186      win_valid     = 1'b1;
L187      win_group_idx = ptr_group;
L188      win_local_idx = ptr_hi_idx;
L189      win_local_gnt = ptr_hi_gnt;
L190    end
L191    else if (after_group_valid) begin
L192      win_valid     = 1'b1;
L193      win_group_idx = after_group_idx;
L194      win_local_idx = group_idx[after_group_idx];
L195      win_local_gnt = group_gnt[after_group_idx];
L196    end
L197    else if (before_group_valid) begin
L198      win_valid     = 1'b1;
L199      win_group_idx = before_group_idx;
L200      win_local_idx = group_idx[before_group_idx];
L201      win_local_gnt = group_gnt[before_group_idx];
L202    end
L203    else if (ptr_lo_valid) begin
L204      win_valid     = 1'b1;
L205      win_group_idx = ptr_group;
L206      win_local_idx = ptr_lo_idx;
L207      win_local_gnt = ptr_lo_gnt;
L208    end
L209  
L210    if (win_valid) begin
L211      for (int l=0;l<GROUP_SIZE;l=l+1) begin
L212        gnt_pad[win_group_idx*GROUP_SIZE+l] = win_local_gnt[l];
L213      end
L214    end
L215    win_idx = PTR_W'({win_group_idx,win_local_idx});
L216  end

L218  always_comb begin
L219    update_valid        = lock ? |(gnt_d1 & req) : win_valid;
L220    update_idx          = lock ? gnt_idx_d1      : win_idx;
L221    next_ptr            = update_idx + 1'b1;
L222    next_ptr_group      = GROUP_W'(next_ptr >> LOCAL_W);
L223    next_ptr_local_mask = {GROUP_SIZE{1'b1}} << LOCAL_W'(next_ptr);
L224  end
```

行號連結：[L118](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv#L118-L135)、[L137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv#L137-L145)、[L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv#L147-L216)、[L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv#L218-L224)
