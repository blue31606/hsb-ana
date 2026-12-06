# `dp_pkt_top`：header 組裝

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **header 組裝**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`dp_pkt_top`](README.md)。

## 概要

FSM 讀設定、狀態、Eth RAM 與位址計算的結果，組成 RoCE（70 B）、CoE（46 B）、ImmDt 與 metadata 四種向量，位元組反轉後交給唯一一個 `hdr_formation` 依 header 類型逐拍送出；每個 host 埠的 `gen_hdr_mux` 再把 header 與 `dp_pkt` 的 payload 接成一個封包，經 `roce_icrc` 送往 `eth_pkt`。

## 重點

- **兩種封裝**：一般是 RoCEv2 RDMA WRITE（Ethernet + IPv4 + UDP + BTH + RETH，70 byte）；1722B 模式是 CoE（直接 Ethernet，EtherType `0x22F0`，46 byte）。
- **資料直接寫進 host 記憶體**：RETH 的位址 = 狀態 RAM 的 `vaddr` × 128 byte，每包往後推；host 不必解析 payload。
- **IPv4 checksum 只算一次**：存在 Eth RAM 給整個 frame 用，成立的前提是每個資料包長度固定（`dp_pkt_len`，不足補 0）。
- **metadata 帶 frame 的完整性與時間**：frame CRC、frame 開始時間、buffer 位址、frame 編號，host 用來檢查與對時。

## 圖

[![header 組裝](dp_pkt_top-header.svg)](dp_pkt_top-header.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### RoCE header（70 byte，`hdr_roce`）

[dp_pkt_top.sv#L1155–L1170](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1155-L1170)。依 byte 順序：

| 層 | 欄位 | 值 |
|---|---|---|
| Ethernet（14） | 目的 MAC / 來源 MAC / EtherType | host MAC（Eth RAM）／裝置 MAC／`0x0800` |
| IPv4（20） | version・IHL・DSCP・ECN | 4・5・0・0 |
| | total length | `dma_len + 60`（WRITE with IMM 時 `+ 64`） |
| | ID・flags・offset・TTL・protocol | 0・DF（`2`）・0・64・UDP（17） |
| | header checksum | Eth RAM 的快取值（見下） |
| | 來源 / 目的 IP | 裝置 IP／host IP |
| UDP（8） | 來源埠 / 目的埠 | 暫存器 `dp_pkt_dev_udp_port`／設定 RAM 的 host UDP 埠 |
| | length・checksum | `dma_len + 40`（IMM `+ 44`）・0（不使用） |
| BTH（12） | opcode | `0x2A` RDMA WRITE Only；metadata 或單包模式的最後一包用 `0x2B` WRITE Only with Immediate |
| | flags・P_Key・dest QP・PSN | 0・`0xFFFF`・設定 RAM 的 QP・狀態 RAM 的 PSN |
| RETH（16） | VA | `vaddr << 7`（page → byte），VA[63:33] 取設定 RAM 的 `PAGE_MSB[31:1]` |
| | R_Key・DMA length | 設定 RAM 的 R_Key・`dma_len`（metadata 固定 128） |

**ImmDt（4 byte）**：4K 模式 `{PSN[19:0], buf_ptr[11:0]}`，非 4K 模式 `{PSN[23:0], 6'h0, buf_ptr[1:0]}`（[L1309](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1309)）——host 由此知道哪個 buffer 已經填滿。

**metadata 內容**（`wr_imm_data`，[L1310](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1310)）：旗標（bit 0 `unsync`：frame 與封包邊界沒對齊、補了 padding；bit 1 `bpw_only`）、PSN、`frame_crc`（整個 frame 的 CRC XOR `dp_pkt_crc_xor`）、frame 開始的 PTP 時間（`sof_ptp`）、這個 frame 的 buffer 位址、`frame_num`、目前 PTP 時間。

**IPv4 checksum 只算一次**：checksum 用 5 級加法樹算（[L1172–L1188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1172-L1188)），把來源 / 目的 IP 和 payload 長度與固定欄位的和（常數 `0xC52D`）加總。它只在讀完整段設定的封包（frame 第一包、最後一包、metadata）時算，存進 Eth RAM；frame 中間的資料包直接沿用。這成立的前提是資料包長度固定——`dp_pkt` 每包一律送 `dp_pkt_len` 拍，資料不足時補 0。

### CoE header（46 byte，`hdr_coe`，1722B 模式）

[L1256–L1269](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1256-L1269)。不經 IP / UDP，直接是 Ethernet 封包：

| 欄位 | 值 |
|---|---|
| 目的 / 來源 MAC | host MAC／裝置 MAC |
| EtherType・subtype・sv | `0x22F0`・`0x82`・1 |
| stream ID | 固定 `0x0000_0000_AAAA_AAAA` |
| ACF 訊息型別・感測器 ID | `0x0C`・VP 編號 |
| 時間戳 | 目前 PTP 時間 64 bit |
| sequence number・channel | PSN[7:0]・設定 RAM QP[5:0] |
| flags[3:0] | 1 = frame 開始（新 frame）、2 = frame 結束（metadata / 單包最後一包） |
| flags[7:4] | 1 = 這包結束在 line 邊界 |
| frame 編號・byte offset | `frame_num[1:0]`・位址[27:0] |

RTL 中 VLAN 與 line type 欄位被註解掉，VLAN 改由 `eth_pkt` 依 `tuser` 插入。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `dp_data_inst` | `dp_axis_tdata`、`dp_axis_tkeep`、`dp_axis_tlast`、`dp_axis_tvalid` |
| ← | `hdr_formation` | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid` |
| → | `u_axis_reg` | `dout_axis_tdata`、`dout_axis_tkeep`、`dout_axis_tlast`、`dout_axis_tuser`、`dout_axis_tvalid`、`hif_is_1722b` |

### 原始碼

**宣告**

```systemverilog
L75   logic [N_HOST-1:0] dp_axis_tvalid;
L76   logic [N_HOST-1:0] dp_axis_tlast;
L77   logic [W_DATA-1:0] dp_axis_tdata    [N_HOST];
L78   logic [W_KEEP-1:0] dp_axis_tkeep    [N_HOST];
L396  logic [N_HOST-1:0]    hif_is_1722b;
L573  logic [W_DATA-1:0] dout_axis_tdata [N_HOST];
L574  logic [W_KEEP-1:0] dout_axis_tkeep [N_HOST];
L575  logic [N_HOST-1:0] dout_axis_tlast;
L576  logic [W_USER-1:0] dout_axis_tuser [N_HOST];
L577  logic [N_HOST-1:0] dout_axis_tvalid;
```

**用到上面訊號的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv)）

```systemverilog
L649  always_ff @(posedge i_pclk) begin
L650    if (i_prst) begin
L651      sif_req     <= '0;
L652      hif_busy    <= '0;
L653      hif_preempt <= '0;
L654      hif_data_en <= '0;
L655      hif_sif_mask <= '{default:'0};
L656      hif_sif_unserved <= '{default:'0};
L657      hif_sif_served <= '0;
L658    end
L659    else begin
L660      hif_sif_unserved <= hif_sif_unserved_nxt;
L661      hif_sif_served   <= hif_sif_served_nxt;
L662      for (int s=0;s<N_INPT;s=s+1) begin
L663        sif_req[s] <= !hif_mask[s] ? '0         : // No SIFs can transmit if host is busy
L664                      (|sif_eof) ? sif_eof[s]  : // Prioritize EOF packets
L665                      (i_axis_tvalid[s]); // Otherwise, prioritize valid packets
L666      end
L667      for (int h=0;h<N_HOST;h=h+1) begin
L668        hif_sif_mask[h] <= hif_sif_served[h] ? '0 : (hif_sif_mask[h] | sif_gnt_r);
L669        if (fsm_preempt && (h == hif_gnt_idx_r))
L670          hif_preempt[h] <= 1'b0;
L671        else if (pkt_commit && (h == hif_gnt_idx_r))
L672          hif_preempt[h] <= 1'b0;
L673        else if (fsm_grant && (h == hif_gnt_idx) && hif_busy[h])
L674          hif_preempt[h] <= 1'b1;
L675  
L676        hif_busy[h]    <= (pkt_commit && (h == hif_gnt_idx_r)) ? 1'b1 :
L677                          (hif_busy[h]) ? !((dout_axis_tvalid[h] && dout_axis_tlast[h] && dout_axis_tready[h]) ||
L678                                           (imm_is_done && (h == hif_gnt_idx_r))) : 1'b0;
L679        hif_data_en[h] <= (hif_data_en[h]) ? hif_busy[h] :
L680                          (h==hif_gnt_idx_r) && hdr_is_busy && !pkt_is_imm;
L681      end
L682    end
L683  end

L776  always_ff @(posedge i_pclk) begin
L777    if (i_prst) begin
L778      roce_state         <= ROCE_IDLE;
L779      fsm_cnt            <= '0;
L780      fsm_cnt_max        <= '0;
L781      fsm_cnt_target     <= '0;
L782      pkt_len_en         <= '0;
L783      pkt_len            <= '0;
L784      sif_eof            <= '0;
L785      pkt_is_imm         <= '0;
L786      hdr_type           <= '0;
L787      hdr_type_d         <= '0;
L788      hdr_type_r         <= '0;
L789      hdr_trigger        <= '0;
L790      sif_gnt_r          <= '0;
L791      hif_gnt_r          <= '0;
L792      sif_gnt_idx_r      <= '0;
L793      sif_gnt_idx_rq     <= '0;
L794      hif_gnt_idx_r      <= '0;
L795      dma_len            <= '0;
L796      hif_is_1722b       <= '0;
L797      hif_is_data_wr_imm <= '0;
L798      tlast_aligned      <= '0;
L799      sts_ram_wren       <= '0;
L800      sif_gnt_unchanged  <= '0;
L801      sif_tlast_done     <= '0;
L802      is_data_wr_imm     <= '0;
L803      sts_ram_rden       <= '0;
L804      sts_ram_addr       <= '0;
L805      crc_ram_wren       <= '0;
L806    end
L807    else if (fsm_preempt) begin
L808      roce_state          <= ROCE_IDLE;
L809      fsm_cnt             <= '0;
L810      fsm_cnt_max         <= '0;
L811      pkt_len_en          <= '0;
L812      hdr_trigger         <= '0;
L813      sts_ram_rden        <= '0;
L814      sts_ram_wren        <= '0;
L815      sif_tlast_done      <= '0;
L816      crc_ram_wren        <= crc_valid[hif_gnt_idx_r];
L817    end
L818    else begin
L819      is_data_wr_imm <= md_disable ? (is_last || single_pkt) : '0;
L820      crc_ram_wren   <= 1'b0;
L821      case (roce_state)
L822        ROCE_IDLE: begin
L823          if (|sif_req) begin
L824            roce_state          <= ROCE_LOAD_STS;
L825            hif_gnt_idx_r      <= hif_gnt_idx;
L826            hif_gnt_r          <= hif_gnt;
L827            sif_gnt_r          <= sif_gnt;
L828            sif_gnt_idx_r      <= sif_gnt_idx;
L829            sif_gnt_idx_rq     <= sif_gnt_idx_r;
L830            sts_ram_rden       <= '1;
L831            sts_ram_addr       <= sif_gnt_idx;
L832          end
L833          fsm_cnt        <= '0;
L834          fsm_cnt_max    <= '0;
L835          hdr_trigger    <= '0;
L836          sif_eof        <= sif_eof | sif_wtlast; // Early tlast from Sensor
L837          sif_tlast_done <= '0;
L838          tlast_aligned  <= '0;
L839          sts_ram_wren   <= '0;
L840        end
L841        ROCE_LOAD_STS: begin
L842          if (crc_valid[hif_gnt_idx_r] && !hif_busy[hif_gnt_idx_r])
L843            crc_ram_wren <= 1'b1;
L844          sif_gnt_unchanged <= (sif_gnt_idx_r == sif_gnt_idx_rq);
L845          if (cfg_ram_rd_valid) begin
L846            fsm_cnt                      <= fsm_cnt + 1;
L847            sts_ram_rden                 <= !cfg_ram_rd_valid;
L848            roce_state                   <= (cfg_ram_rd_valid) ? ROCE_GRANT : ROCE_LOAD_STS;
L849            pkt_is_imm                   <= sif_eof[sif_gnt_idx_r];
L850            pkt_len                      <= (eth_pkt_len[hif_gnt_idx_r]<<PAGES_TO_CYCLES);
L851          end
L852        end
L853        ROCE_GRANT: begin
L854          if (cfg_ram_rd_valid) begin
L855            fsm_cnt                           <= fsm_cnt + 1;
L856            roce_state                        <= ROCE_CALC;
L857            hdr_type                          <= {pkt_is_imm, pkt_is_1722b};
L858            hdr_type_d                        <= {pkt_is_imm, pkt_is_1722b};
L859            hdr_type_r                        <= {pkt_is_imm, pkt_is_1722b};
L860            // Either Read all of Config RAM, or just enough to read + calculate the next packet
L861            fsm_cnt_max                       <= (is_new || is_last || pkt_is_imm) ? 5'd18 : 5'd7;
L862            fsm_cnt_target                    <= (is_first_run)                    ? 5'd18                                       :
L863                                                 (single_pkt && md_disable && sif_gnt_unchanged) ? 'd2                           :
L864                                                 (is_new || is_last || pkt_is_imm) ? 5'd18                                       :
L865                                                                                     DUMP_CLK_CYCLES                             ;
L866            dma_len                           <= (pkt_is_imm) ? 'd128: (cycle_32byte) ? 'd32 : cur_pkt_len << CYCLES_TO_BYTES;
L867          end
L868        end
L869        ROCE_CALC: begin
L870          sif_tlast_done              <= '0;
L871          fsm_cnt                     <= fsm_cnt + (((cfg_ram_rd_valid && !fsm_cnt_hold && !fsm_preempt) ||
L872                                                    (pkt_commit && (fsm_cnt != fsm_cnt_max))));
L873          hdr_trigger                 <= '0;
L874          pkt_len_en                  <= '0;
L875          dma_len                     <= (cfg_ram_rd_valid && !fsm_preempt) ?
L876                                        ((pkt_is_imm) ? 'd128 : (cycle_32byte) ? 'd32 : cur_pkt_len << CYCLES_TO_BYTES) :
L877                                        dma_len;
L878          if (pkt_commit) begin
L879            pkt_len_en[hif_gnt_idx_r]         <= !pkt_is_imm;
L880            hdr_trigger                       <= md_disable ? !pkt_is_imm : '1;
L881            sif_tlast_done[hif_gnt_idx_r]     <= '1;
L882            hdr_type                          <= {pkt_is_imm, pkt_is_1722b};
L883            hdr_type_d                        <= {pkt_is_imm, pkt_is_1722b};
L884            hdr_type_r                        <= {pkt_is_imm, pkt_is_1722b};
L885            hif_is_1722b[hif_gnt_idx_r]       <= pkt_is_1722b;
L886            hif_is_data_wr_imm[hif_gnt_idx_r] <= is_data_wr_imm;
L887            if (pkt_is_imm)
L888              tlast_aligned <= imm_tlast_aligned;
L889            if (crc_valid[hif_gnt_idx_r])
L890              crc_ram_wren <= 1'b1;
L891          end
L892          if (fsm_cnt == fsm_cnt_max &&
L893              (pkt_commit || (cfg_ram_rd_valid && (fsm_cnt_target != fsm_cnt_max)))) begin
L894            roce_state <= ROCE_STORE;
L895          end
L896          sif_eof                  <= sif_eof | sif_wtlast; // Early tlast from Sensor
L897        end
L898        ROCE_STORE: begin
L899          hdr_trigger              <= '0;
L900          pkt_len_en               <= '0;
L901          sif_tlast_done           <= '0;
L902          if (fsm_cnt >= 'd9) begin
L903            roce_state               <= ROCE_HDR_WAIT;
L904            sif_eof[sif_gnt_idx_r]   <= (pkt_is_imm) ? '0 : (single_pkt || is_last);
L905            sts_ram_wren             <= '1;
L906          end
L907          fsm_cnt <= fsm_cnt + 1;
L908        end
L909        ROCE_HDR_WAIT: begin
L910          fsm_cnt           <= '0;
L911          roce_state        <= (hdr_is_busy) ? ROCE_HDR_WAIT : ROCE_IDLE;
L912          sif_eof           <= sif_eof | sif_wtlast; // Early tlast from Sensor
L913          sts_ram_wren      <= '0;
L914        end
L915      endcase
L916    end
L917  end
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L649](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L649-L683)、[L776](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L776-L917)

</details>
