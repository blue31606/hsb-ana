# `dp_pkt_top`：header FSM

位置：[`HOLOLINK_top`](../README.md) › [`dp_pkt_top`](README.md) › **header FSM**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`dp_pkt_top`](README.md)。

## 概要

一個 FSM 服務所有 VP 與 host 埠。IDLE 時 rrarb 選出 VP；LOAD_STS 到 CALC 逐拍讀這個 VP 的設定 word 並算出位址與 header 欄位；到 `fsm_cnt_target` 時做 commit 握手，同時啟動 `dp_pkt`（payload）與 `dp_pkt_hdr`（header）；STORE 回寫狀態 RAM；HDR_WAIT 等共用的 header 產生器空下來。中間封包只讀 7 個 word，而且 commit 可以等上一包快送完時才發生，所以 header 計算與上一包的傳送重疊（見 [performance §3](../system/performance.md#3-hsb-內部的封包間隔逐拍模型)）。紅色是 preempt：有 frame 結束待送時放棄資料封包的計算，讓 metadata 先送。

## 重點

- **一個 FSM 服務所有 VP 與 host 埠**：每次只處理一個封包的 header，VP 之間靠狀態 RAM 記住各自的進度，所以加 VP 不加邏輯。
- **計算和傳送重疊**：FSM 先讀設定、算位址，到 commit 點才啟動 payload 與 header；commit 可以等上一包快送完才發生，封包之間幾乎沒有空檔。
- **中間封包走快路徑**：只讀 7 個設定 word（commit 點 7），MAC / IP / checksum 用 Eth RAM 的快取；frame 第一包、最後一包、metadata 走完整的 18 步。
- **frame 結尾的 metadata 優先**：其他 VP 的 frame 結束時，正在算的資料包可以被 preempt 放棄，讓 metadata 先送；被放棄的狀態沒寫回，不會漏包。
- **每個 frame = 若干資料包 + 一個 metadata 包**：metadata 用 WRITE with Immediate，host 收到 ImmDt 就知道哪個 buffer 已經填滿。

## 圖

[![header FSM](dp_pkt_top-fsm.svg)](dp_pkt_top-fsm.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 各狀態做什麼

`roce_state`（[dp_pkt_top.sv#L776–L915](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L776-L915)）。`fsm_cnt` 是讀設定 RAM 的步數，也是 CALC 內的時間軸。

| 狀態 | 做什麼 | 往下一個狀態 |
|---|---|---|
| IDLE | `axis_sif_arb`（rrarb）有選出的 VP（`sif_req`）時，記下 VP 編號 `sif_gnt_idx` 與 host 埠 `hif_gnt_idx`，送出狀態 RAM 讀取。同時累積各 VP 提早結束的 frame（`sif_eof`）。 | 有請求 → LOAD_STS |
| LOAD_STS | 等設定 RAM 第一筆讀出。決定這次送什麼：這個 VP 已有 frame 結束待處理（`sif_eof`）就送 **metadata**（`pkt_is_imm`，RDMA WRITE with Immediate），否則送資料；`pkt_len` = 暫存器 `dp_pkt_len`（page）換算成拍數。上一包的 CRC 已算好且 host 埠不忙時寫回 CRC RAM。 | 讀到資料 → GRANT |
| GRANT | `hdr_type = {imm, 1722B}`；決定這次要讀多少步（`fsm_cnt_max`：新 frame、最後一包或 metadata 讀 18 步，否則 7 步）與 commit 點（`fsm_cnt_target`，見下）；`dma_len` = metadata 128 byte，否則封包長度。 | → CALC |
| CALC | 每讀到一筆設定 `fsm_cnt` 加一，並跑位址計算管線（buffer 起點 + `PAGE_INC × buf_ptr`、`vaddr`、下一包位址、line end）。`fsm_cnt` = 15 把新的 PSN 寫回設定 RAM 的 `0x3C`；= 17 寫 Eth RAM。到 commit 點且條件成立時 **commit**：啟動 `dp_pkt` 搬 payload（`pkt_len_en`）與 `dp_pkt_hdr` 產生 header（`hdr_trigger`）。 | `fsm_cnt` 到 max 且已 commit → STORE |
| STORE | `fsm_cnt` ≥ 9 時把下一個狀態寫回狀態 RAM，更新 `sif_eof`（送完 metadata 清掉；資料包是 frame 最後一包時設起，下一輪就送 metadata）。 | → HDR_WAIT |
| HDR_WAIT | 等唯一的 header 產生器（`hdr_formation`）空下來。 | 不忙 → IDLE |

### commit 點（`fsm_cnt_target`）

| 情況 | commit 點 | 意義 |
|---|---|---|
| 這個 VP 第一次執行 | 18 | 所有設定讀完才送 |
| 單包模式（`md_disable`）且連續同一個 VP | 2 | 幾乎立刻送，背對背 |
| 新 frame、最後一包、metadata | 18 | header 要用到完整設定（MAC / IP / checksum） |
| 其他（frame 中間的資料包） | `DUMP_CLK_CYCLES`（4K 模式 7、非 4K 5） | 只需要位址相關的設定，其餘用 Eth RAM 快取 |

到 commit 點時若 host 埠還在送上一包（`pkt_len_en_stall`），或 VP 的資料還沒到（`commit_wait`），`fsm_cnt` 停住等（`fsm_cnt_hold`）；條件成立的那拍才真正 commit：
`pkt_commit = commit_pending && host 埠不忙 && 沒有 preempt && (metadata || VP 有資料)`（[L960–L961](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L960-L961)）。
因為 commit 可以等到上一包快送完才發生，header 的計算和上一包的傳送是重疊的。

### preempt（紅色路徑）

在 LOAD_STS / GRANT / CALC 處理**資料包**時，若同一個 host 埠上另一個 VP 的 frame 已經結束（`sif_eof` / `sif_wtlast`），或到 commit 點發現這個 VP 已沒有資料（`pkt_no_data_abort`），且 `hif_preempt` 允許，就放棄這次計算直接回 IDLE（[L952–L958](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L952-L958)）。
目的是讓 frame 結尾的 metadata 儘早送出，不被其他 VP 的資料包擋住。被放棄的 VP 狀態沒有寫回，下次重新計算，所以不會漏包或重送。

## 相關

| 對象 | 關係 |
|---|---|
| [狀態 RAM（sts_ram）](dp_pkt_top-sts.md) | 讀（LOAD_STS）／回寫（STORE） |
| [CRC RAM（crc_ram）](dp_pkt_top-crcram.md) | 讀／回寫 |
| [Eth RAM（eth_ram）](dp_pkt_top-ethram.md) | 寫（fsm_cnt 17）／讀 |

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_config_ram` | `cfg_ram_data`、`cfg_ram_rd_valid` |
| ← | `dp_data_inst` | `crc_idx`、`crc_out`、`crc_valid`、`hif_not_busy_soon`、`sif_tlast`、`unsync`、`unsync_cnt` |
| ← | `u_reg_map` | `ctrl_reg` |
| ← | `hdr_formation` | `hdr_is_busy` |
| ← | `axis_sif_arb` | `sif_gnt`、`sif_gnt_idx_arb` |
| ← | `u_dp_pkt_ts` | `sof_ptp` |
| → | `axis_sif_arb` | `arb_idle`、`sif_req` |
| → | `u_config_ram` | `cfg_ram_rd_en`、`cfg_ram_wr_en`、`cfg_ram_wrdata`、`w_cfg_ram_addr` |
| → | `dp_data_inst` | `crc_in`、`cur_pkt_len`、`pkt_len_en`、`sif_gnt_idx_r`、`sif_tlast_done` |
| → | `hdr_formation` | `hdr_trigger`、`hif_tuser`、`w_hdr_type`、`wr_imm_be`、`wr_imm_pkt_be` |
| → | `u_dp_pkt_ts` | `ram_rd`、`sif_gnt_idx_r` |
| → | `u_reg_map` | `stat_reg` |

### 原始碼

**宣告**

```systemverilog
L93   logic [N_HOST-1:0]  pkt_len_en;
L94   logic [N_HOST-1:0]  sif_tlast_done;
L96   logic [W_CNT-1:0]   cur_pkt_len;
L98   logic [W_CNT-1:0]   unsync_cnt [N_HOST];
L100  logic [W_INPT-1:0]  sif_gnt_idx_r;
L104  logic [N_INPT-1:0]  sif_tlast [N_HOST];
L105  logic [N_HOST-1:0]  unsync;
L106  logic [N_HOST-1:0]  hif_not_busy_soon;
L108  logic [31:0]       crc_in;
L109  logic [31:0]       crc_out [N_HOST];
L110  logic [W_INPT-1:0] crc_idx [N_HOST];
L111  logic [N_HOST-1:0] crc_valid;
L120      logic [31:0] ctrl_reg [dp_pkt_nctrl];
L121      logic [31:0] stat_reg [dp_pkt_nstat];
L199  logic [79:0] sof_ptp;
L202  logic        ram_rd;
L240  logic [31:0] cfg_ram_data;
L242  logic [8:0]  w_cfg_ram_addr;
L243  logic        cfg_ram_rd_valid;
L244  logic        cfg_ram_wr_en;
L245  logic        cfg_ram_rd_en;
L246  logic [31:0] cfg_ram_wrdata;
L528  logic  [W_USER-1:0] hif_tuser;
L546  logic [N_INPT-1:0]     sif_req;
L547  logic [N_INPT-1:0]     sif_gnt;
L549  logic [W_INPT_IDX-1:0] sif_gnt_idx_arb;
L570  logic              hdr_is_busy;
L581  logic              arb_idle;
```

**用到上面訊號的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv)）

```systemverilog
L144      assign w_dev_udp_port  [i] = ctrl_reg[dp_pkt_dev_udp_port][15:0];

L145      assign vp_mask         [i] = ctrl_reg[dp_pkt_vip_mask];

L146      assign eth_pkt_len     [i] = ctrl_reg[dp_pkt_len][7:0];

L147      assign crc_xor         [i] = ctrl_reg[dp_pkt_crc_xor];

L148      assign stat_reg        [0] = '0;

L269  assign w_cfg_ram_addr[8:4] = cfg_ram_addr[8:4];

L272      assign w_cfg_ram_addr[3:0] = (cfg_ram_addr[3:0] == 4'h0) ? 4'h6               :
L273                                   (cfg_ram_addr[3:0] == 4'h1) ? 4'h4               :
L274                                   (cfg_ram_addr[3:0] == 4'h2) ? 4'h2               :
L275                                   (cfg_ram_addr[3:0] == 4'h3) ? 4'h3               :
L276                                   (cfg_ram_addr[3:0] == 4'h4) ? 4'h0               :
L277                                   (cfg_ram_addr[3:0] == 4'h5) ? 4'h1               :
L278                                   (cfg_ram_addr[3:0] == 4'h6) ? 4'h5               :
L279                                   (cfg_ram_addr[3:0] == 4'h7) ? 4'hA               :
L280                                   (cfg_ram_addr[3:0] == 4'h8) ? 4'hB               :
L281                                   (cfg_ram_addr[3:0] == 4'h9) ? 4'h8               :
L282                                   (cfg_ram_addr[3:0] == 4'hA) ? 4'h9               :
L283                                   (cfg_ram_addr[3:0] == 4'hB) ? 4'hD               :
L284                                                                cfg_ram_addr[3:0];

L287      assign w_cfg_ram_addr[3:0] =(cfg_ram_addr[3:0] == 4'h0) ? 4'h6               :
L288                                  (cfg_ram_addr[3:0] == 4'h1) ? 4'h0               :
L289                                  (cfg_ram_addr[3:0] == 4'h2) ? 4'hC               :
L290                                  (cfg_ram_addr[3:0] == 4'h3) ? 4'h2 + buf_ptr[1:0]:
L291                                  (cfg_ram_addr[3:0] == 4'h4) ? 4'h1               :
L292                                  (cfg_ram_addr[3:0] == 4'h5) ? 4'h7               :
L293                                  (cfg_ram_addr[3:0] == 4'h6) ? 4'h8               :
L294                                  (cfg_ram_addr[3:0] == 4'h7) ? 4'h9               :
L295                                  (cfg_ram_addr[3:0] == 4'h8) ? 4'hA               :
L296                                  (cfg_ram_addr[3:0] == 4'h9) ? 4'hB               :
L297                                  (cfg_ram_addr[3:0] == 4'hA) ? 4'hD               :
L298                                                                cfg_ram_addr[3:0];

L460  always_ff @(posedge i_pclk) begin
L461    if (i_prst) begin
L462      sensor_is_1722b <= '0;
L463      sensor_is_md_disable <= '0;
L464    end
L465    else begin
L466      if (BUFFER_4K_REG) begin
L467        sensor_is_1722b[sif_gnt_idx_r]      <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h5)) ? cfg_ram_data[24] : sensor_is_1722b[sif_gnt_idx_r];
L468        sensor_is_md_disable[sif_gnt_idx_r] <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h9)) ? cfg_ram_data[16] : sensor_is_md_disable[sif_gnt_idx_r];
L469      end
L470      else begin
L471        sensor_is_1722b[sif_gnt_idx_r]      <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h2)) ? cfg_ram_data[24] : sensor_is_1722b[sif_gnt_idx_r];
L472        sensor_is_md_disable[sif_gnt_idx_r] <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hA)) ? cfg_ram_data[16] : sensor_is_md_disable[sif_gnt_idx_r];
L473      end
L474    end
L475  end

L479      always_ff @(posedge i_pclk) begin
L480        roce_buf_len        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h1)) ? cfg_ram_data[31:0] : roce_buf_len;
L481        roce_buf_inc        <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h2)) ? cfg_ram_data[25:0] : roce_buf_inc;
L482        roce_buf_start[24:0]<= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h3)) ? cfg_ram_data[31:7] : roce_buf_start[24:0];
L483        roce_buf_start[25]  <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h4)) ? cfg_ram_data[0]    : roce_buf_start[25];
L484        roce_buf_fixed_msb  <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h4)) ? {cfg_ram_data[31:1],1'b0} : roce_buf_fixed_msb;
L485        roce_dest_qp        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h5)) ? cfg_ram_data[23:0]  : roce_dest_qp;
L486        threshold_idx       <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h5)) ? cfg_ram_data[31:25] : threshold_idx;
L487        rkey                <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h6)) ? cfg_ram_data[31:0] : rkey;
L488        roce_buf_ptr_start  <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h7)) ? cfg_ram_data[27:16]: roce_buf_ptr_start;
L489        roce_buf_ptr_end    <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h7)) ? cfg_ram_data[11:0] : roce_buf_ptr_end;
L490        sif_ip_addr         <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h8)) ? cfg_ram_data[31:0] : sif_ip_addr;
L491        sif_udp_port        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h9)) ? cfg_ram_data[15:0] : sif_udp_port;
L492        sif_mac_addr[31:0]  <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hA)) ? cfg_ram_data[31:0] : sif_mac_addr[31:0];
L493        sif_mac_addr[47:32] <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hB)) ? cfg_ram_data[31:0] : sif_mac_addr[47:32];
L494        sif_tuser           <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hC)) ? cfg_ram_data[W_USER-1:0] : sif_tuser;
L495      end

L498      always_ff @(posedge i_pclk) begin
L499        roce_buf_len        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h1)) ? cfg_ram_data[31:0] : roce_buf_len;
L500        roce_dest_qp        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h2)) ? cfg_ram_data[23:0]  : roce_dest_qp;
L501        threshold_idx       <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h2)) ? cfg_ram_data[31:25] : threshold_idx;
L502        roce_buf_fixed_msb  <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h3)) ? cfg_ram_data[31:0] : roce_buf_fixed_msb;
L503        roce_buf_start      <= pkt_is_1722b ? '0 : (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h4)) ? cfg_ram_data[31:0] : roce_buf_start;
L504        rkey                <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h5)) ? cfg_ram_data[31:0] : rkey;
L505        roce_buf_mask       <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h6)) ? cfg_ram_data[3:0]  : roce_buf_mask;
L506        sif_mac_addr[31:0]  <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h7)) ? cfg_ram_data[31:0] : sif_mac_addr[31:0];
L507        sif_mac_addr[47:32] <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h8)) ? cfg_ram_data[31:0] : sif_mac_addr[47:32];
L508        sif_ip_addr         <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'h9)) ? cfg_ram_data[31:0] : sif_ip_addr;
L509        sif_udp_port        <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hA)) ? cfg_ram_data[15:0] : sif_udp_port;
L510        sif_tuser           <= (cfg_ram_rd_valid && (cfg_ram_addr[3:0] == 4'hB)) ? {cfg_ram_data[3], cfg_ram_data[2:0], 1'b0, cfg_ram_data[15:4]} : sif_tuser;
L511      end

L516  assign ram_rd = (roce_state == ROCE_IDLE) && tlast_aligned;

L534  assign hif_tuser       = eth_ram_data[112+:W_USER];

L605  always_ff @(posedge i_pclk) begin
L606    if (i_prst) begin
L607      sif_data_pending_r <= '0;
L608    end
L609    else if (fsm_preempt || pkt_commit) begin
L610      sif_data_pending_r <= sif_data_pending_r & ~sif_gnt_r;
L611    end
L612    else if (fsm_grant) begin
L613      sif_data_pending_r <= sif_data_pending_r | sif_gnt;
L614    end
L615    else if (overlap_fsm_active && !i_axis_tvalid[sif_gnt_idx_r]) begin
L616      sif_data_pending_r <= sif_data_pending_r & ~sif_gnt_r;
L617    end
L618    else if (overlap_fsm_active && sif_req[sif_gnt_idx_r]) begin
L619      sif_data_pending_r <= sif_data_pending_r | sif_gnt_r;
L620    end
L621  end
```

（只列前 120 行，其餘見原始檔。）

行號連結：[L144](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L144-L144)、[L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L145-L145)、[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L146-L146)、[L147](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L147-L147)、[L148](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L148-L148)、[L269](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L269-L269)、[L272](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L272-L284)、[L287](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L287-L298)、[L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L460-L475)、[L479](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L479-L495)、[L498](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L498-L511)、[L516](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L516-L516)、[L534](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L534-L534)、[L605](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L605-L621)

</details>
