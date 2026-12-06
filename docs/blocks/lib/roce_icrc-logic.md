# `roce_icrc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`roce_icrc`](roce_icrc.md)。

## 概要

RoCEv2 ICRC 計算。進來的封包先經 `axis_mask_data` 把 IP / UDP / BTH 中規定不參與 ICRC 的欄位（TTL、checksum、FECN 等）以 `mask`（由六段 `hdr_mask` 組成）蓋成 1，再進 CRC：每個成交的 beat 由 `eth_crc_inst` 算出「累積到第 j 個 byte」的 `crc_next[j]`，`crc_s` 存整拍之後的值；最後一拍依 `tkeep` 找到最後一個有效 byte，取該位置的 CRC 取反成 `fcs_w`。`tkeep_reduced` 把幾種已知的 RoCE 尾拍長度（WRITE、WRITE IMM、AETH）對應成固定樣式。算好的 ICRC 寫進 `crc_buffer`，資料路徑到封包尾端時（`crc_pkt_done`）彈出，附加到封包後面。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `eth_crc_inst` | `crc_next` |
| ← | `u_axis_reg_crc` | `mskr_axis_tkeep`、`mskr_axis_tlast`、`mskr_axis_tuser`、`mskr_axis_tvalid` |
| → | `eth_crc_inst` | `crc_s` |
| → | `crc_buffer` | `fcs_w`、`fcs_w_valid`、`fifo_rden` |
| → | `axis_mask_data` | `mask` |

### 原始碼

**宣告**

```systemverilog
L42   logic [31:0] fcs_cmb_r      ;
L43   logic        fcs_cmb_valid_r;
L45   logic [4       :0] del_axis_tvalid;
L46   logic [4       :0] del_axis_tlast;
L47   logic [W_KEEP-1:0] del_axis_tkeep [4:0];
L48   logic [W_DATA-1:0] del_axis_tdata [4:0];
L49   logic [W_USER-1:0] del_axis_tuser [4:0];
L50   logic [4       :0] del_axis_tready;
L51   logic [4       :0] del_crc_en;
L53   logic fifo_tready;
L60   logic              drp_valid;
L62   logic              drp_axis_tvalid;
L63   logic              drp_axis_tlast;
L64   logic [W_KEEP-1:0] drp_axis_tkeep;
L65   logic [W_DATA-1:0] drp_axis_tdata;
L66   logic              drp_axis_tuser;
L67   logic              drp_axis_tready;
L68   logic              o_drp_axis_tready;
L70   logic              msk_axis_tvalid;
L71   logic              msk_axis_tlast;
L72   logic [W_KEEP-1:0] msk_axis_tkeep;
L73   logic [W_DATA-1:0] msk_axis_tdata;
L74   logic              msk_axis_tuser;
L75   logic              msk_axis_tready;
L77   logic              mskr_axis_tvalid;
L78   logic              mskr_axis_tlast;
L79   logic [W_KEEP-1:0] mskr_axis_tkeep;
L80   logic [W_DATA-1:0] mskr_axis_tdata;
L81   logic              mskr_axis_tuser;
L82   logic              mskr_axis_tready;
L106  logic [5:0][63:0] hdr_mask;
L107  logic [64*6-1:0]  mask;
L160  logic [W_KEEP-1:0] tkeep_reduced;
L181  logic [31:0] crc_s;
L182  logic [31:0] fcs_r;
L183  logic [31:0] fcs_w;
L184  logic        fcs_w_valid;
L185  logic [31:0] crc_next[W_KEEP-1:0];
L238  logic fifo_rden;
L239  logic fifo_empty;
L240  logic axis_rx_fire;
L241  logic crc_pkt_start;
L242  logic crc_pkt_done;
L243  logic rx_in_pkt;
L244  logic rx_in_pkt_nxt;
L245  logic [1:0] crc_inflight_cnt;
L246  logic [1:0] crc_inflight_cnt_nxt;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv)）

```systemverilog
L104  assign drp_valid = (o_axis_rx_tready && i_crc_en && i_axis_rx_tvalid);

L109  assign hdr_mask   = {64'hffffffffffffffff,         //Initialize with all 1's to mimic a LRH
L110                       64'h000000000000ff00,        //Set TOS to 1's
L111                       64'h00000000ffff00ff,        //Set TTL and IP Checksum to 1's
L112                       64'h0000000000000000,
L113                       64'h00000000ffff0000,        //Set UDP Checksum to 1's
L114                       64'h00000000000000ff         //Set BTH F, B, and Rsrv6 to 1's
L115                      };

L117  assign mask = {hdr_mask[0],hdr_mask[1],hdr_mask[2],hdr_mask[3],hdr_mask[4],hdr_mask[5]};

L173  assign tkeep_reduced = (mskr_axis_tkeep == ROCE_WRD_KEEP                         ) ? ROCE_WRD_KEEP     :
L174                         (mskr_axis_tkeep == ROCE_WRI_KEEP                         ) ? ROCE_WRI_KEEP     :
L175                         ((mskr_axis_tkeep == ROCE_WRI_32B_KEEP) && (W_DATA >= 512)) ? ROCE_WRI_32B_KEEP :
L176                         (mskr_axis_tkeep == ROCE_AETH_KEEP)                         ? ROCE_AETH_KEEP :
L177                                                                                       '1                ;

L200  always_comb begin
L201    fcs_w = '0;
L202    fcs_w_valid = '0;
L203    if (mskr_axis_tlast & mskr_axis_tvalid & mskr_axis_tready) begin
L204      fcs_w_valid = '1;
L205      fcs_w = ~crc_next[0];
L206      for (j=0;j<W_KEEP;j=j+1) begin
L207        if (tkeep_reduced[j]) begin
L208          fcs_w = ~crc_next[j];
L209        end
L210      end
L211    end
L212  end

L214  always @(posedge pclk) begin
L215    if (prst) begin
L216      crc_s  <= '1;
L217      fcs_r  <= '0;
L218    end
L219    else begin
L220      if (mskr_axis_tvalid && mskr_axis_tready) begin
L221        crc_s <= crc_next[W_KEEP-1];
L222        if (mskr_axis_tlast) begin
L223          fcs_r <= fcs_w;
L224          crc_s <= '1;
L225        end
L226      end
L227    end
L228  end

L231  assign mskr_axis_tready = '1;

L265  assign axis_rx_fire  = i_axis_rx_tvalid && del_axis_tready [0] && fifo_tready;

L266  assign crc_pkt_start = axis_rx_fire && !rx_in_pkt && i_crc_en;

L267  assign crc_pkt_done  = o_axis_tx_tlast && i_axis_tx_tready && o_axis_tx_tvalid && del_crc_en [4];

L269  always_comb begin
L270    rx_in_pkt_nxt = rx_in_pkt;
L271    if (axis_rx_fire) begin
L272      rx_in_pkt_nxt = !i_axis_rx_tlast;
L273    end
L274  
L275    case ({crc_pkt_start, crc_pkt_done})
L276      2'b10: crc_inflight_cnt_nxt = crc_inflight_cnt + 1'b1;
L277      2'b01: crc_inflight_cnt_nxt = crc_inflight_cnt - 1'b1;
L278      default: crc_inflight_cnt_nxt = crc_inflight_cnt;
L279    endcase
L280  end

L282  always @(posedge pclk) begin
L283    if (prst) begin
L284      rx_in_pkt          <= '0;
L285      crc_inflight_cnt  <= '0;
L286      fifo_tready        <= '1;
L287    end
L288    else begin
L289      rx_in_pkt         <= rx_in_pkt_nxt;
L290      crc_inflight_cnt <= crc_inflight_cnt_nxt;
L291      fifo_tready       <= rx_in_pkt_nxt || (crc_inflight_cnt_nxt < 2'd2);
L292    end
L293  end

L295  always @(posedge pclk) begin
L296    if (prst) begin
L297      fifo_rden <= '0;
L298    end
L299    else begin
L300      // Pop the FIFO when the last cycle of the packet is reached and the CRC is enabled
L301      fifo_rden <= crc_pkt_done && !fifo_empty;
L302    end
L303  end

L306  assign fcs_cmb_valid_r = !fifo_empty && !fifo_rden;

L331  assign del_axis_tvalid [0] = i_axis_rx_tvalid && fifo_tready ;

L332  assign del_axis_tlast  [0] = i_axis_rx_tlast  ;

L333  assign del_axis_tkeep  [0] = i_axis_rx_tkeep  ;

L334  assign del_axis_tdata  [0] = i_axis_rx_tdata  ;

L335  assign del_axis_tuser  [0] = i_axis_rx_tuser  ;

L336  assign del_crc_en      [0] = i_crc_en         ;

L337  assign o_axis_rx_tready    = del_axis_tready [0] && fifo_tready;
```

行號連結：[L104](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L104-L104)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L109-L115)、[L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L117-L117)、[L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L173-L177)、[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L200-L212)、[L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L214-L228)、[L231](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L231-L231)、[L265](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L265-L265)、[L266](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L266-L266)、[L267](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L267-L267)、[L269](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L269-L280)、[L282](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L282-L293)、[L295](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L295-L303)、[L306](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L306-L306)、[L331](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L331-L331)、[L332](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L332-L332)、[L333](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L333-L333)、[L334](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L334-L334)、[L335](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L335-L335)、[L336](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L336-L336)、[L337](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L337-L337)

</details>
