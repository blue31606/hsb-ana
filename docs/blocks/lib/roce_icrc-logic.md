# `roce_icrc`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](roce_icrc-logic.svg)](roce_icrc-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `eth_crc_inst` | `crc_next` |
| ← | `u_axis_reg_crc` | `mskr_axis_tkeep`、`mskr_axis_tlast`、`mskr_axis_tuser`、`mskr_axis_tvalid` |
| → | `eth_crc_inst` | `crc_s` |
| → | `crc_buffer` | `fcs_w`、`fcs_w_valid`、`fifo_rden` |
| → | `axis_mask_data` | `mask` |

## 宣告

```systemverilog
L77   logic              mskr_axis_tvalid;
L78   logic              mskr_axis_tlast;
L79   logic [W_KEEP-1:0] mskr_axis_tkeep;
L81   logic              mskr_axis_tuser;
L107  logic [64*6-1:0]  mask;
L181  logic [31:0] crc_s;
L183  logic [31:0] fcs_w;
L184  logic        fcs_w_valid;
L185  logic [31:0] crc_next[W_KEEP-1:0];
L238  logic fifo_rden;
```

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv)）：

```systemverilog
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
```

行號連結：[L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L117-L117)、[L173](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L173-L177)、[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L200-L212)、[L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L214-L228)、[L295](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L295-L303)、[L306](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/roce/roce_icrc.sv#L306-L306)
