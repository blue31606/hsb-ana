# `rrarb`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`routing_table`](../routing_table/README.md) › [`rrarb`](rrarb.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`rrarb`](rrarb.md)。

## 概要

分組式輪詢（round-robin）仲裁器。`ptr` 指向上次得到授權者的下一個；請求分成 `N_GROUP` 組、每組 `GROUP_SIZE` 個，以降低大量請求時的邏輯深度。勝出順序：指標所在組裡、指標之後的請求（`ptr_hi`）→ 指標之後的組（`after_group`）→ 指標之前的組（`before_group`）→ 指標所在組裡、指標之前的請求（`ptr_lo`）——效果等同把所有請求攤平後從指標開始找第一個。鎖定規則與 priority_arb 相同：上一拍的授權仍在請求、或 `STICKY_EN` 且不 idle 時沿用 `gnt_d1` / `gnt_idx_d1`；不 idle 又沒鎖時輸出 0。只在 `idle` 時更新指標到這次授權者的下一個，所以每個請求者輪流得到一個完整封包。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `idle`、`req` |
| → | `其他（輸出埠）` | `gnt`、`gnt_idx` |

### 原始碼

**宣告**

```systemverilog
L41   logic [WIDTH-1:0]      gnt_d1;   // grant vector from last cycle.
L42   logic [PTR_W-1:0]      gnt_idx_d1;
L43   logic [PTR_W-1:0]      ptr;      // first request index to check for round-robin priority.
L44   logic [PTR_W-1:0]      next_ptr;
L45   logic [GROUP_W-1:0]    ptr_group;
L46   logic [GROUP_W-1:0]    next_ptr_group;
L47   logic [GROUP_SIZE-1:0] ptr_local_mask;
L48   logic [GROUP_SIZE-1:0] next_ptr_local_mask;
L50   logic [PAD_WIDTH-1:0]  req_pad;
L51   logic [PAD_WIDTH-1:0]  gnt_pad;
L52   logic [GROUP_SIZE-1:0] group_req     [N_GROUP];
L53   logic [GROUP_SIZE-1:0] group_gnt     [N_GROUP];
L54   logic [LOCAL_W-1:0]    group_idx     [N_GROUP];
L55   logic [N_GROUP-1:0]    group_valid;
L56   logic [N_GROUP-1:0]    group_after_ptr;
L57   logic [N_GROUP-1:0]    group_before_ptr;
L59   logic [GROUP_SIZE-1:0] ptr_hi_req;
L60   logic [GROUP_SIZE-1:0] ptr_lo_req;
L61   logic [GROUP_SIZE-1:0] ptr_hi_gnt;
L62   logic [GROUP_SIZE-1:0] ptr_lo_gnt;
L63   logic [LOCAL_W-1:0]    ptr_hi_idx;
L64   logic [LOCAL_W-1:0]    ptr_lo_idx;
L65   logic                  ptr_hi_valid;
L66   logic                  ptr_lo_valid;
L68   logic [GROUP_W-1:0]    after_group_idx;
L69   logic [GROUP_W-1:0]    before_group_idx;
L70   logic                  after_group_valid;
L71   logic                  before_group_valid;
L73   logic [GROUP_SIZE-1:0] win_local_gnt;
L74   logic [LOCAL_W-1:0]    win_local_idx;
L75   logic [GROUP_W-1:0]    win_group_idx;
L76   logic [PTR_W-1:0]      win_idx;
L77   logic                  win_valid;
L78   logic [PTR_W-1:0]      update_idx;
L79   logic                  update_valid;
L81   logic                  lock;   // set if the granted request from last cycle is still asserted
L84     logic [GROUP_SIZE-1:0] onehot;
L85     logic [LOCAL_W-1:0]    idx;
L86     logic                  valid;
L103    logic [GROUP_W-1:0] idx;
L104    logic               valid;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/rrarb.sv)）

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

</details>
