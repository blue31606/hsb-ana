# `axis_drop_tail`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`sensor_tx_pkt_proc`](../sensor_tx_pkt_proc/README.md) › [`axis_drop_tail`](axis_drop_tail.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_drop_tail`](axis_drop_tail.md)。

## 概要

把每個封包最後 `DROP_BYTES` 個 byte（例如 FCS）去掉。資料先經 `DROP_CYCLES` 級管線延遲（`reg_axis_*`），等到看到輸入的 `tlast` 時就知道尾端在哪：用輸入 `tkeep` 右移 `DROP_MOD` 算出新的最後一拍 `tkeep`（`tkeep_calc`），並由 `tlast_seen` 的移位樣式決定輸出 `tlast` 提早落在哪一拍。若要去掉的 byte 剛好佔滿一整拍（`drop_full_cycle`），那一拍的 `tvalid` 被拿掉，`tlast` 移到前一拍並改用 `tkeep_remaining`。前一包的 `tlast` 還在管線裡時又來新包的 `tlast`，就先記成 `tlast_pending` / `tkeep_pending`，等前一包離開再處理，所以背對背的短封包也正確。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_rx_*（輸入埠）` | `i_axis_rx_tdata`、`i_axis_rx_tkeep`、`i_axis_rx_tlast`、`i_axis_rx_tuser`、`i_axis_rx_tvalid` |
| → | `o_axis_tx_*（輸出埠）` | `o_axis_tx_tdata`、`o_axis_tx_tkeep`、`o_axis_tx_tlast`、`o_axis_tx_tuser`、`o_axis_tx_tvalid` |

### 原始碼

**宣告**

```systemverilog
L46   logic [DROP_CYCLES-1:0] reg_axis_tvalid;
L47   logic [DWIDTH-1:0]      reg_axis_tdata  [DROP_CYCLES];
L48   logic [DROP_CYCLES-1:0] reg_axis_tlast;
L49   logic [W_USER-1:0]      reg_axis_tuser  [DROP_CYCLES];
L50   logic [W_KEEP-1:0]      reg_axis_tkeep  [DROP_CYCLES];
L85   logic [2:0]             tlast_seen;
L87   logic [W_KEEP-1:0]      tkeep_calc;
L88   logic [W_KEEP-1:0]      tkeep_remaining;
L89   logic                   drop_full_cycle;
L90   logic                   cycle_is_valid;
L95   logic                   tlast_pending;
L96   logic [W_KEEP-1:0]      tkeep_pending;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv)）

```systemverilog
L53   always_ff @(posedge i_clk) begin
L54     if (i_rst) begin
L55       reg_axis_tvalid    <= '{default:'0};
L56       reg_axis_tdata     <= '{default:'0};
L57       reg_axis_tlast     <= '{default:'0};
L58       reg_axis_tuser     <= '{default:'0};
L59       reg_axis_tkeep     <= '{default:'0};
L60     end
L61     else begin
L62       for (int i=0; i<DROP_CYCLES; i++) begin
L63         if (i==0) begin
L64           reg_axis_tvalid[0]      <= i_axis_rx_tvalid;
L65           reg_axis_tdata [0]      <= i_axis_rx_tdata;
L66           reg_axis_tlast [0]      <= i_axis_rx_tlast;
L67           reg_axis_tuser [0]      <= i_axis_rx_tuser;
L68           reg_axis_tkeep [0]      <= i_axis_rx_tkeep;
L69         end
L70         else begin
L71           reg_axis_tvalid[i]      <= reg_axis_tvalid[i-1];
L72           reg_axis_tdata [i]      <= reg_axis_tdata [i-1];
L73           reg_axis_tlast [i]      <= reg_axis_tlast [i-1];
L74           reg_axis_tuser [i]      <= reg_axis_tuser [i-1];
L75           reg_axis_tkeep [i]      <= reg_axis_tkeep [i-1];
L76         end
L77       end
L78     end
L79   end

L98   always_ff @(posedge i_clk) begin
L99     if (i_rst) begin
L100      tlast_seen      <= '0;
L101      tkeep_calc      <= '0;
L102      tkeep_remaining <= '0;
L103      tlast_pending   <= '0;
L104      tkeep_pending   <= '0;
L105    end
L106    else begin
L107      tlast_seen[2:1] <= tlast_seen[1:0];
L108      if (tlast_seen[0]) begin
L109        if (reg_axis_tlast[DROP_CYCLES-1]) begin
L110          // Previous packet's tlast is exiting the pipeline this cycle.
L111          if (tlast_pending) begin
L112            // Service the pending tlast first (it entered the pipeline earlier).
L113            // Its data is already at reg[DROP_CYCLES-1], so advance tlast_seen
L114            // to 3'b011 to match on this cycle (for non-drop_full_cycle) or
L115            // to allow the pattern to progress correctly.
L116            tlast_seen <= 3'b011;
L117            {tkeep_calc,tkeep_remaining}  <= ({tkeep_pending,{W_KEEP{1'b1}}} >> (DROP_MOD));
L118            // If a new input tlast also arrives, it becomes the new pending.
L119            if (i_axis_rx_tvalid & i_axis_rx_tlast) begin
L120              tkeep_pending <= i_axis_rx_tkeep;
L121              // tlast_pending stays 1
L122            end
L123            else begin
L124              tlast_pending <= '0;
L125            end
L126          end
L127          else if (i_axis_rx_tvalid & i_axis_rx_tlast) begin
L128            // New packet tlast arriving, no pending – re-arm immediately
L129            tlast_seen <= 1'b1;
L130            {tkeep_calc,tkeep_remaining}  <= ({i_axis_rx_tkeep,{W_KEEP{1'b1}}} >> (DROP_MOD));
L131          end
L132          else begin
L133            tlast_seen <= '0;
L134            tkeep_calc <= '0;
L135          end
L136        end
L137        else begin
L138          // Previous packet's tlast hasn't exited the pipeline yet.
L139          // If a new packet's tlast arrives now, capture it as pending.
L140          if (i_axis_rx_tvalid & i_axis_rx_tlast & !tlast_pending) begin
L141            tlast_pending <= 1'b1;
L142            tkeep_pending <= i_axis_rx_tkeep;
L143          end
L144        end
L145      end
L146      else begin
L147        if (i_axis_rx_tvalid & i_axis_rx_tlast) begin
L148          tlast_seen[0]                 <= '1;
L149          {tkeep_calc,tkeep_remaining}  <= ({i_axis_rx_tkeep,{W_KEEP{1'b1}}} >> (DROP_MOD));
L150        end
L151      end
L152    end
L153  end

L155  assign drop_full_cycle = (!tkeep_calc[0]) || (DROP_MOD == 0);

L156  assign cycle_is_valid  = ((tlast_seen[0] && drop_full_cycle) ? o_axis_tx_tlast : '1);

L163  assign o_axis_tx_tvalid = reg_axis_tvalid [DROP_CYCLES-1] & cycle_is_valid;

L164  assign o_axis_tx_tdata  = reg_axis_tdata  [DROP_CYCLES-1];

L165  assign o_axis_tx_tlast  = (drop_full_cycle ? (tlast_seen[2:0] == 'b001) : (tlast_seen[2:0] == 'b011));

L166  assign o_axis_tx_tuser  = reg_axis_tuser  [DROP_CYCLES-1];

L167  assign o_axis_tx_tkeep  = (!o_axis_tx_tlast)              ? '1              :  // if not last, keep all bits
L168                            (drop_full_cycle && DROP_MOD != 0) ? tkeep_remaining :  // full beat dropped, non-zero partial: use preceding beat
L169                                                                 tkeep_calc;        // all other cases: use computed tkeep
```

行號連結：[L53](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv#L53-L79)、[L98](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv#L98-L153)、[L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv#L155-L155)、[L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv#L156-L156)、[L163](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv#L163-L163)、[L164](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv#L164-L164)、[L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv#L165-L165)、[L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv#L166-L166)、[L167](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_drop_tail.sv#L167-L169)

</details>
