# `packetizer_top`

位置：[`HOLOLINK_top`](../README.md) › **`packetizer_top`**（`packetizer_top_inst`）

## 功能綜觀

每個 sensor RX 通道一份，位於 sensor RX 介面與 `dp_pkt_top` 之間。輸入是感測器時脈（SIF）下的一條 AXIS 串流，一個 AXIS 封包就是一個 frame；輸出是 host 時脈（HIF）下 `VP_COUNT` 條 AXIS 串流（Virtual Port，VP），每個 VP 之後由 `dp_pkt_top` 各自封包化送往 host。

本模組做三件事：

1. **位元重排**：把感測器的打包格式（例如 CSI-2 RAW10 / RAW12）在位元層級重新排列。方式由合成參數 `PACKETIZER_ENABLE` 決定：`0` 不重排、`1` 可程式化排序網路（設定 RAM）、`2` 固定 pattern 查表。
2. **分配到 VP 並跨時脈**：依排程把資料寫入一或多個 VP；VP 內的 FIFO 把資料從 SIF 時脈搬到 HIF 時脈。
3. **frame 邊界與背壓**：偵測 frame 第一拍（SOF）送給 `dp_pkt_top` 記錄時間；限制同時在途的 frame 結尾數，並在 VP 快滿時停止接收輸入。

控制與統計經 APB 暫存器（`u_reg_map`）：`pack_ctrl` 設定排程與 bypass，`pack_ram_addr` / `pack_ram_data` 寫設定 RAM，`pack_scratch` 選固定 pattern。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv)（601 行）。分類：封包資料路徑。

## 方塊圖

[![packetizer_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) | 本模組的 APB 暫存器。 |
| `u_wr_en_sync` | [`data_sync`](../lib/data_sync.md) | 把設定 RAM 的寫入脈衝從 APB 時脈同步到 SIF 時脈。 |
| `u_sof_sync` | [`pulse_sync`](../lib/pulse_sync.md) | 把 frame 開始脈衝從 SIF 時脈同步到 HIF 時脈。 |
| `u_eof_sync` | [`pulse_sync`](../lib/pulse_sync.md) | 把 VP 0 的 frame 結束脈衝從 HIF 時脈同步回 SIF 時脈。 |
| `packetizer_static_inst` | [`packetizer_static`](packetizer_static.md) | `PACKETIZER_ENABLE = 2` 時的資料路徑。 |
| `packetizer_inst` | [`packetizer`](packetizer.md) | `PACKETIZER_ENABLE = 1` 時的資料路徑。 |
| `bypass_vp` | [`virtual_port`](virtual_port.md) | `PACKETIZER_ENABLE = 0` 時每個 VP 一份 `virtual_port`。 |
| 本層邏輯「輸入接收・SOF 偵測・背壓」 | — | 接收輸入、追蹤 frame 邊界並產生輸入背壓。 |
| 本層邏輯「排程 FSM」 | — | 依排程逐拍控制資料路徑。 |

### `u_reg_map`（s_apb_reg）

本模組的 APB 暫存器。控制字：`pack_scratch`（固定 pattern ID）、`pack_ram_addr`、`pack_ram_data`、`pack_ctrl`（`ld_arr`、`pad_enable`、`duplicate`、`max_addr`、`latency`、啟用位元）；狀態字：輸入 `tvalid` 拍數與 frame 數。APB 時脈寫入，輸出端（`i_pclk`）接 SIF 時脈，控制字直接給排程 FSM 與資料路徑使用。

- 輸入來自：埠 `APB`（APB）；本層邏輯「排程 FSM」（stat_reg）
- 輸出送往：`packetizer_static_inst`（duplicate、static_pattern_select）；`packetizer_inst`（duplicate、wr_data）；`bypass_vp`（dvalid_vp）
- 參數：`N_CTRL = pack_nctrl`、`N_STAT = pack_nstat`、`W_OFST = w_ofst`
- 原始碼：[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L86-L90)

### `u_wr_en_sync`（data_sync）

把設定 RAM 的寫入脈衝從 APB 時脈同步到 SIF 時脈。寫入 `pack_ram_data`（offset 0x08）的 APB 交易在 APB 時脈產生單拍脈衝 `wr_en_r`；這個 3 級同步器把它送到 SIF 時脈。本層取同步後訊號的下降緣 `wr_en_fall` 作為設定 RAM 的寫入致能，送進 `packetizer_inst`。

- 輸入來自：本層邏輯「排程 FSM」（wr_en_r）
- 輸出送往：`packetizer_inst`（wr_en_fall）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 3`
- 原始碼：[L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L155-L159)

### `u_sof_sync`（pulse_sync）

把 frame 開始脈衝從 SIF 時脈同步到 HIF 時脈。SIF 時脈下的 frame 開始脈衝 `sif_sof` 轉成 HIF 時脈的單拍脈衝，輸出為 `o_sof`（所有 VP 共用同一個）。`dp_pkt_top` 的 `dp_pkt_ts` 用它記錄 frame 開始時的 PTP 時間。

- 輸入來自：埠 `i_axis_*`（sif_sof）
- 輸出送往：本模組的輸出埠（o_sof）
- 原始碼：[L224](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L224)

### `u_eof_sync`（pulse_sync）

把 VP 0 的 frame 結束脈衝從 HIF 時脈同步回 SIF 時脈。VP 0 在 HIF 時脈送出 frame 最後一拍時（`out_is_last`）產生脈衝，同步回 SIF 時脈後讓 `last_buf` 減 1。`last_buf` 計算已收進來、還沒從 VP 0 送出的 frame 結尾數，到 2 時輸入端暫停接收。

- 輸入來自：`packetizer_static_inst`（out_is_last）；`packetizer_inst`（out_is_last）；`bypass_vp`（out_is_last）
- 輸出送往：本層邏輯「輸入接收・SOF 偵測・背壓」（out_is_last_sync）
- 原始碼：[L233](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L233)

### `packetizer_static_inst`（packetizer_static）

`PACKETIZER_ENABLE = 2` 時的資料路徑。依 `pack_scratch` 選定的固定 pattern，把最近幾拍輸入中的位元逐一路由到輸出位置，再寫入各 VP（VP 在它內部）。該 pattern 的排程長度（`latency`、`max_addr`、`ld_arr`）也由它查表後回傳給排程 FSM，取代 `pack_ctrl` 的對應欄位。

- 輸入來自：`u_reg_map`（duplicate、static_pattern_select）；本層邏輯「排程 FSM」（PACK_IDLE_*、pack_* 等 3 組、＋pack_din 等 5 條）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；`u_eof_sync`（out_is_last）；本層邏輯「排程 FSM」（static_pattern_latency 等 4 條）；本層邏輯「輸入接收・SOF 偵測・背壓」（w_vp_almost_full、w_vp_is_empty）
- 參數：全部直接沿用本模組的同名參數
- 所在區塊：if `gen_static_pack_inst`（PACKETIZER_ENABLE == 2）
- 原始碼：[L483](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L483-L489)

### `packetizer_inst`（packetizer）

`PACKETIZER_ENABLE = 1` 時的資料路徑。內含設定 RAM（由 `wr_en_fall` 與 `pack_ram_addr` 寫入），每一列記錄：排序網路如何置換位元、輸出各段取最近哪一拍、寫入哪個 VP。排程 FSM 每拍給出列號與有效旗標，它依該列產生輸出並寫入 VP（VP 在它內部）。

- 輸入來自：`u_reg_map`（duplicate、wr_data）；`u_wr_en_sync`（wr_en_fall）；本層邏輯「排程 FSM」（PACK_IDLE_*、pack_* 等 3 組、＋pack_din 等 5 條）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；`u_eof_sync`（out_is_last）；本層邏輯「輸入接收・SOF 偵測・背壓」（w_vp_almost_full、w_vp_is_empty）
- 參數：`SORT_ENABLE = SORT_ENABLE_INT`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：if `gen_pack_inst`（PACKETIZER_ENABLE）
- 原始碼：[L518](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L518-L531)

### `bypass_vp`（virtual_port）

`PACKETIZER_ENABLE = 0` 時每個 VP 一份 `virtual_port`。資料不重排：`pack_dvalid` 為 1 的每一拍把整個輸入字寫入 VP。VP 0 一律寫入；其他 VP 只有 `pack_ctrl` 的 `duplicate` 為 1 時才寫入同一份資料。

- 輸入來自：`u_reg_map`（dvalid_vp）；本層邏輯「排程 FSM」（pack_*、＋pack_din、pack_dvalid）
- 輸出送往：埠 `o_axis_*`（o_axis_*）；`u_eof_sync`（out_is_last）；本層邏輯「輸入接收・SOF 偵測・背壓」（w_vp_almost_full、w_vp_is_empty）
- 參數：`VP_SIZE = DIN_WIDTH`、`CTRL_WIDTH = 1`、`DYNAMIC_VP = 0`（其餘參數直接沿用本模組的同名參數）
- 所在區塊：else `gen_bypass_vp`；for（j<VP_COUNT）
- 原始碼：[L559](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L559-L566)

### 本層邏輯「輸入接收・SOF 偵測・背壓」

接收輸入、追蹤 frame 邊界並產生輸入背壓。`pkt_active` 表示正在 frame 中，`sif_sof` 是 frame 第一拍；`last_buf` 計數在途的 frame 結尾。`o_axis_tready` 由三者決定：在途 frame 結尾未滿 2、VP 沒有快滿、排程 FSM 這拍要讀輸入。`pack_ctrl` 的啟用位元為 0 時，所有輸入拍都標成 bypass。

- 輸入來自：埠 `i_axis_*`（i_axis_*）；`u_eof_sync`（out_is_last_sync）；`packetizer_static_inst`（w_vp_almost_full、w_vp_is_empty）；`packetizer_inst`（w_vp_almost_full、w_vp_is_empty）；`bypass_vp`（w_vp_almost_full、w_vp_is_empty）
- 詳細說明：[輸入接收・SOF 偵測・背壓](packetizer_top-rx.md)

### 本層邏輯「排程 FSM」

依排程逐拍控制資料路徑。它決定三件事：要不要從輸入讀一拍、目前在排程的第幾列、送進資料路徑的這一拍是否有效。依據是 `ld_arr`（每列是否讀新輸入）、`max_addr`（排程列數減 1）、`latency`（先累積幾拍）；固定 pattern 模式改用查表值。狀態為 IDLE、WAIT、RUN、WAIT2、PATTERN、PAD：line 結束時以 PATTERN 跑完剩下的列，`pad_enable` 時以 PAD 把 line 的輸出補到 64 byte 的倍數。

- 輸入來自：`packetizer_static_inst`（static_pattern_latency 等 4 條）
- 輸出送往：`packetizer_static_inst`（PACK_IDLE_*、pack_* 等 3 組、＋pack_din 等 5 條）；`packetizer_inst`（PACK_IDLE_*、pack_* 等 3 組、＋pack_din 等 5 條）；`bypass_vp`（pack_*、＋pack_din、pack_dvalid）；`u_reg_map`（stat_reg）；`u_wr_en_sync`（wr_en_r）
- 詳細說明：[排程 FSM](packetizer-prog.md)

## 運作細節

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`packetizer_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv) | 600 | 暫存器、排程狀態機、模式選擇 |
| [`packetizer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv) | 279 | 可程式化資料路徑：設定 RAM、排序網路、VP |
| [`packetizer_static.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv) | 254 | 固定 pattern 資料路徑：查表式位元路由 |
| [`packetizer_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_pkg.sv) | 121 | 固定 pattern catalog（自動產生） |
| [`odd_even_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv) | 90 | Batcher odd-even merge 排序網路（當作可程式化置換網路用） |
| [`virtual_port.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv) | 257 | VP：位元累積、跨時脈 FIFO |

實例：[`HOLOLINK_top.sv#L1482`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1482)。

### 介面

| 方向 | 名稱 | 時脈 | 說明 |
|---|---|---|---|
| in | `i_axis_*` | SIF | 感測器串流。**一個 AXIS 封包 = 一個 frame**；`tuser[0]` = 這個 beat 不經過重排（bypass），`tuser[1]` = line 結束 |
| out | `o_axis_tready` | SIF | |
| out | `o_axis_*[VP_COUNT]` | HIF | 每個 VP 一條 AXIS |
| out | `o_sof[VP_COUNT]` | HIF | frame 開始脈衝（所有 VP 相同） |

### 行為

#### 輸入接收與 frame 追蹤（`packetizer_top`）

| 訊號 | 定義 | 原始碼 |
|---|---|---|
| `buf_rd_val` | `i_axis_tvalid && o_axis_tready`：這一拍有 beat 被接收 | [L403](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L403) |
| `pkt_active` | 收到 frame 第一個 beat 後設 1，收到 `tlast` 清 0 | [L212–L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L212-L214) |
| `sif_sof` | `tvalid && !pkt_active && tready`：frame 的第一個 beat | [L242](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L242) |
| `last_buf` | 2 bit 計數：SIF 端收到 `tlast` 加 1；VP 0 在 HIF 端送出 `tlast`（經 `pulse_sync` 回來）減 1 | [L211](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L211)、[L221–L240](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L221-L240) |
| `last_tready` | `last_buf` 達 2（或為 1 且這拍又收到 `tlast`）時拉低：最多 2 個 frame 結尾在途 | [L217](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L217) |
| `inp_tuser` / `buf_tuser` | `W_USER < 2` 時補 0；`pack_ctrl[28] = 0` 時強制 `tuser[0] = 1`（整個串流走 bypass） | [L264–L267](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L264-L267) |

`last_buf` 只看 VP 0 的輸出（`out_is_last` 用 `o_axis_tvalid[0]`），所以其他 VP 的 frame 結尾不會釋放這個額度（[L222](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L222)）。

#### 排程 FSM

狀態用 one-hot 編碼（[L177–L185](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L177-L185)），轉移在 [L406–L452](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L406-L452)：

| 狀態 | 進入條件 | 行為 | 離開 |
|---|---|---|---|
| `IDLE` | reset、line / frame 處理完 | `buf_rd_req = 1`：每拍都可收 beat | 非 bypass beat 進來：`latency = 0` → `RUN`（若同拍 `tlast` 且 `max_addr = 0` 則留在 `IDLE`），否則 → `WAIT`；bypass 的 line 結尾（`tuser[1]`）且 `pad_enable` → `PAD` |
| `WAIT` | `latency ≠ 0` | 累積 `latency` 拍歷史；`ram_rd_addr` 只在最後一拍前進 | `latency_cnt == latency − 1` → `RUN` |
| `RUN` | | 每拍依 `ld_shift[0]`（目前列的 `ld_arr` bit）決定是否讀新 beat | 收到 `tlast` 或 `tuser[1]`、或列號到 `max_addr` 且上一個 beat 是 `tlast`：`latency ≠ 0` → `WAIT2`；列未跑完 → `PATTERN`；否則依補齊需求 → `PAD` / `IDLE` |
| `WAIT2` | line / frame 結束且有 latency | 不讀輸入，讓管線中剩下的歷史排出 | 到 `latency − 1` 後 → `PATTERN` / `PAD` / `IDLE` |
| `PATTERN` | line 結束時列還沒跑到 `max_addr` | 不讀輸入，用 0 補滿 pattern 剩下的列 | 列跑完 → `PAD` / `IDLE` |
| `PAD` | `pad_enable = 1` | 輸出 0，直到這條 line 的輸出拍數是 `PAD_CYCLES` 的倍數 | `cnt == PAD_CYCLES − 2` → `IDLE` |
| `PACK_DELAY` | **無**：沒有任何轉移會進入此狀態 | 停讀 `PACK_LATENCY = 0xF` 拍 | 死碼 |

輔助邏輯：

- **`buf_rd_req`**（[L456–L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L456-L460)）：`WAIT2` / `PATTERN` / `PAD` 與 `DELAY` 不讀；上一拍 VP 快滿（`r_pack_tready = 0`）不讀；`IDLE` 一律讀；其他狀態只在 `ld_nxt` 為 1 時讀。最後 `o_axis_tready = last_tready & buf_rd_req`（[L598](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L598)）。`o_axis_tready` 由 `ld_nxt && i_axis_tvalid` 決定，與 `i_axis_tvalid` 有組合關係。
- **列計數**（[L344–L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L344-L370)）：`ram_sos`（`IDLE` 且這拍沒收 beat、或 `latency ≠ 0`）把列號歸 0 並重新載入 `ld_shift = ld_arr`；`ram_advance` 時列號加 1、`ld_shift` 右移；列號 ≥ `max_addr` 時繞回 0。**APB 寫 RAM 也會把列號設成 `pack_ram_addr[3:0]`**（[L353–L356](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L353-L356)），所以串流進行中寫 RAM 會打亂排程。
- **`pack_dvalid`**（[L394–L397](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L394-L397)）：送進資料路徑的有效旗標。`IDLE` 時 = `buf_rd_val`（包括 bypass beat，IDLE 是 bypass 的主要路徑）；PAD 類狀態一律有效（輸出 0 或歷史資料）；`DELAY` 為 0；其他狀態 = 讀到非 bypass beat，或這一列不讀輸入（`!ld_nxt`，用歷史產生輸出）。
- **`pack_stall`**（[L390](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L390)）：上一列不讀輸入，資料路徑的歷史暫存器不前移。
- **`cnt`**（[L463–L468](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L463-L468)）：每條 line 的輸出拍數，用來決定補齊長度。`PAD_CYCLES = 64 / (DIN_WIDTH / 8)`（[L68–L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L68-L71)）：64-bit 輸入時 8 拍；`DIN_WIDTH ≥ 512` 時 `NO_PAD`。

下圖是 host 軟體 `Csi10ToPacked10` 使用的 RAW10 排程：每 16 列有 1 列不讀輸入，所以每 15 個輸入 beat（120 byte）產生 16 個輸出 beat（128 byte）。

![packetizer RAW10 排程](../timing/packetizer_raw10.svg)

#### 設定 RAM 寫入

| 步驟 | 時脈 | 原始碼 |
|---|---|---|
| APB 寫 offset 0x08（`pack_ram_data`）且 `pready` → `wr_en` | APB | [L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L140) |
| `wr_en` 先在 APB 時脈打一拍 | APB | [L145–L153](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L145-L153) |
| 3 級 `data_sync` 到 SIF 時脈；`wr_en_fall` 偵測同步後脈衝的**下降緣** | SIF | [L155–L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L155-L175)、[L590](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L590) |
| `ram_addr = {pack_ram_addr[15:4], ram_rd_addr}`：上半選 RAM 區塊、下半是列號（寫入時列號已被設成 `pack_ram_addr[3:0]`） | SIF | [L591–L592](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L591-L592) |

`wr_en_r` 是 1 個 APB 時脈寬的脈衝，經 `data_sync` 送到 SIF 時脈。

寫入順序：host 軟體與 testbench 都**先寫 `pack_ctrl`，再寫 RAM**（testbench 註解說明原因：每次 RAM 寫入都會把 `ld_arr` 重新載入 `ld_shift`）。

#### SOF

`sif_sof` 經 `pulse_sync` 到 HIF 時脈，所有 VP 共用同一個 `o_sof`（[L224–L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L224-L249)）。`dp_pkt_ts` 用它記錄 frame 開始的 PTP 時間。

#### host 軟體的排程（交叉比對）

`src/hololink/core/packetizer_program.cpp`：

| 程式 | `pack_ctrl` | 解碼 |
|---|---|---|
| `Csi10ToPacked10` | `0x11F1FFF7` | enable、latency 1、`max_addr` F、pad、`ld_arr` 0xFFF7：每 16 列有 1 列（第 3 列）不讀輸入 |
| `Csi12ToPacked12` | `0x11210007` | enable、latency 1、`max_addr` 2、pad、`ld_arr` 0x0007 |
| `disable()` | `0` | `pack_ctrl[28] = 0` → bypass |

`Csi10ToPacked10::get_output_size()` 以「每 120 輸入 byte 產生 128 輸出 byte、line 結尾補完整個循環」計算；`padded_output_size()` 再補到 64 byte（`LINE_PAD_BYTES`），與 RTL 的 `PAD` 狀態一致。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個分支包含的 instance、程式範圍，以及設定值。

### `PACKETIZER_ENABLE`

`PACKETIZER_ENABLE` 在 RTL 中有三個值，各自產生不同的資料路徑：

| 值 | 產生的 generate block | 資料路徑 | 排程（ld_arr / max_addr / latency）來源 |
|---|---|---|---|
| `0` | `gen_bypass_vp` ＋ `gen_sw_schedule` | 每個 VP 一個 `virtual_port`，`VP_SIZE = DIN_WIDTH`、`CTRL_WIDTH = 1`、`DYNAMIC_VP = 0`；`ctrl` 直接接 `pack_dvalid`，每拍整個 `DIN_WIDTH` 字寫入 VP FIFO。`dvalid_vp[0] = pack_dvalid`，其餘 VP 只有在 `duplicate`（`pack_ctrl` bit 17）為 1 時才收到同一份資料。沒有排序網路，也沒有 SORT / CLEAR / VP RAM。 | 暫存器：`reg_ld_arr = pack_ctrl[15:0]`、`reg_max_addr = pack_ctrl[23:20]`、`reg_latency = pack_ctrl[27:24]` |
| `1`（非 0 且非 2） | `gen_pack_inst` ＋ `gen_sw_schedule` | `packetizer`：schedule RAM 驅動的 odd-even 排序網路（`SORT_ENABLE_INT`）、CLEAR 欄位與 VP 選擇；每個 row 由 RAM 決定要把哪幾段位元送到哪個 VP。`SORT_ENABLE_INT = (SORT_RESOLUTION == DIN_WIDTH) ? 0 : SORT_ENABLE`。 | 同上，暫存器 |
| `2` | `gen_static_pack_inst` ＋ `gen_static_schedule` | `packetizer_static`：沒有 pattern RAM，排序網路由固定 catalog 決定；`static_pattern_index[5:0]`（`pack_scratch[7:0]`）選 pattern，`PATTERN_MASK` 可在合成時刪掉不用的 pattern。 | 由 catalog 查表；在 `PACK_IDLE` 收到第一拍時鎖存，整個傳輸期間維持；不支援的 ID（ID 0 或被 mask 掉）→ `buf_bypass = 1`，排程改為 `ld_arr = 16'hFFFF`、`max_addr = 0`、`latency = 0`（每個 row 讀一拍） |

三種模式共用的部分：輸入 `axis_buffer`、`pack_ctrl` bit 28（`bypass_packetizer = !bit28`）與 `tuser[0]` 的 bypass 判斷、pack FSM。

`HOLOLINK_top` 以 `SIF_RX_PACKETIZER_EN[i]` 傳入；`SIF_RX_PACKETIZER_EN[i]` 為 0 時，`HOLOLINK_top` 同時把 `VP_COUNT` 設為 1、`VP_SIZE` 設為 32、`SORT_RESOLUTION` 設為 2、`NUM_CYCLES` 設為 1（`HOLOLINK_top.sv` L1465–L1471），為非 0 時使用 `SIF_RX_VP_COUNT` / `SIF_RX_VP_SIZE` / `SIF_RX_SORT_RESOLUTION` / `SIF_RX_NUM_CYCLES[i]`。

| 條件 | 包含的 instance | 原始碼 |
|---|---|---|
| `PACKETIZER_ENABLE == 2` | `packetizer_static_inst`（packetizer_static） | [L480–L516](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L480-L516) |
| `PACKETIZER_ENABLE` | `packetizer_inst`（packetizer） | [L517–L555](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L517-L555) |
| 以上條件都不成立（`else`） | `bypass_vp`（virtual_port） | [L556–L586](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L556-L586) |

只有宣告、assign 或 always 的分支：

- `PACKETIZER_ENABLE == 2`：[L270–L312](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L270-L312)
- 以上條件都不成立（`else`）：[L313–L318](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L313-L318)

設定值：

- `PACKETIZER_ENABLE` 預設 `0`
- `HOLOLINK_top` 的 `packetizer_top_inst` 傳入 `SIF_RX_PACKETIZER_EN[i]`；各板級：cpnx100-eth-sensor-bridge `{0 , 1 , 1 }`、mfp200-eth-sensor-bridge `{0 , 0 }`、mipi_cpnx_ref_design `'{default:1}`、rfsoc-pynq `'{default:'0}`、s10_sensor_bridge `'{default:'1}`

## 暫存器

[暫存器位址與欄位](packetizer_top-regs.md)：`u_reg_map`，共 6 個暫存器。

## 參考

<details markdown="1"><summary>參數（14）</summary>

| 參數 | 預設值 | 原始碼註解 |
|---|---|---|
| `DIN_WIDTH` | `64` |  |
| `SORT_ENABLE` | `1` |  |
| `SORT_RESOLUTION` | `2` |  |
| `PIPE_DEPTH` | `3` |  |
| `VP_COUNT` | `1` |  |
| `VP_SIZE` | `32` |  |
| `DOUT_WIDTH` | `64` |  |
| `NUM_CYCLES` | `3` |  |
| `DYNAMIC_VP` | `1` |  |
| `MIXED_VP_SIZE` | `1` |  |
| `MTU` | `1500` |  |
| `PACKETIZER_ENABLE` | `0` |  |
| `W_USER` | `1` |  |
| `PATTERN_MASK` | `{64{1'b1}}` |  |

</details>

<details markdown="1"><summary>上層實例化時覆寫的參數</summary>

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`packetizer_top_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1495) | `DIN_WIDTH = SIF_RX_WIDTH[i]`、`DOUT_WIDTH = `HOST_WIDTH`、`W_USER = `DATAUSER_WIDTH`、`SORT_RESOLUTION = PACK_SORT_RESOLUTION`、`VP_COUNT = PACK_VP_COUNT`、`VP_SIZE = PACK_VP_SIZE`、`MIXED_VP_SIZE = PACK_MIXED_VP_SIZE`、`DYNAMIC_VP = PACK_DYN_VP`、`NUM_CYCLES = PACK_NUM_CYCLES`、`PACKETIZER_ENABLE = SIF_RX_PACKETIZER_EN[i]`、`PATTERN_MASK = PACK_PATTERN_MASK`、`MTU = `HOST_MTU` |

</details>

<details markdown="1"><summary>連線明細（24）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_map` | `packetizer_static_inst` | duplicate、static_pattern_select | `duplicate`、`static_pattern_select` |
| `u_reg_map` | `packetizer_inst` | duplicate、wr_data | `duplicate`、`wr_data` |
| `u_reg_map` | `bypass_vp` | dvalid_vp | `dvalid_vp` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `輸入接收・SOF 偵測・背壓` | i_axis_* | `i_axis_tdata`、`i_axis_tlast`、`i_axis_tuser` |
| `i_axis_*（輸入）` | `u_sof_sync` | sif_sof | `sif_sof` |
| `packetizer_static_inst` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `packetizer_inst` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `bypass_vp` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `packetizer_static_inst` | `u_eof_sync` | out_is_last | `out_is_last` |
| `packetizer_inst` | `u_eof_sync` | out_is_last | `out_is_last` |
| `bypass_vp` | `u_eof_sync` | out_is_last | `out_is_last` |
| `u_eof_sync` | `輸入接收・SOF 偵測・背壓` | out_is_last_sync | `out_is_last_sync` |
| `u_sof_sync` | `其他（輸出）` | o_sof | `o_sof` |
| `packetizer_static_inst` | `排程 FSM` | static_pattern_latency 等 4 條 | `static_pattern_latency`、`static_pattern_ld_arr`、`static_pattern_max_addr`、`static_pattern_supported` |
| `packetizer_static_inst` | `輸入接收・SOF 偵測・背壓` | w_vp_almost_full、w_vp_is_empty | `w_vp_almost_full`、`w_vp_is_empty` |
| `packetizer_inst` | `輸入接收・SOF 偵測・背壓` | w_vp_almost_full、w_vp_is_empty | `w_vp_almost_full`、`w_vp_is_empty` |
| `bypass_vp` | `輸入接收・SOF 偵測・背壓` | w_vp_almost_full、w_vp_is_empty | `w_vp_almost_full`、`w_vp_is_empty` |
| `u_wr_en_sync` | `packetizer_inst` | wr_en_fall | `wr_en_fall` |
| `排程 FSM` | `packetizer_static_inst` | PACK_IDLE_*、pack_* 等 3 組<br/>＋pack_din 等 5 條 | `PACK_IDLE`、`pack_din`、`pack_dvalid`、`pack_stall`、`pack_tlast`、`pack_tuser`、`pack_wait`、`ram_rd_addr` …（共 9） |
| `排程 FSM` | `packetizer_inst` | PACK_IDLE_*、pack_* 等 3 組<br/>＋pack_din 等 5 條 | `PACK_IDLE`、`pack_din`、`pack_dvalid`、`pack_stall`、`pack_tlast`、`pack_tuser`、`pack_wait`、`ram_addr` …（共 9） |
| `排程 FSM` | `bypass_vp` | pack_*<br/>＋pack_din、pack_dvalid | `pack_din`、`pack_dvalid`、`pack_tlast` |
| `排程 FSM` | `u_reg_map` | stat_reg | `stat_reg` |
| `排程 FSM` | `u_wr_en_sync` | wr_en_r | `wr_en_r` |

</details>

<details markdown="1"><summary>埠（21）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `i_pclk` | 輸入 | 1 |
| `i_prst` | 輸入 | 1 |
| `i_sclk` | 輸入 | 1 |
| `i_srst` | 輸入 | 1 |
| `o_sof` | 輸出 | `[VP_COUNT-1:0]` |
| `i_aclk` | 輸入 | 1 |
| `i_arst` | 輸入 | 1 |
| `i_apb_m2s` | 輸入 | `apb_m2s` |
| `o_apb_s2m` | 輸出 | `apb_s2m` |
| `i_axis_tvalid` | 輸入 | 1 |
| `i_axis_tlast` | 輸入 | 1 |
| `i_axis_tdata` | 輸入 | `[DIN_WIDTH-1:0]` |
| `i_axis_tkeep` | 輸入 | `[DKEEP_WIDTH-1:0]` |
| `i_axis_tuser` | 輸入 | `[W_USER-1:0]` |
| `o_axis_tready` | 輸出 | 1 |
| `o_axis_tvalid` | 輸出 | `[VP_COUNT-1:0]` |
| `o_axis_tlast` | 輸出 | `[VP_COUNT-1:0]` |
| `o_axis_tdata` | 輸出 | `[DOUT_WIDTH-1:0]` |
| `o_axis_tkeep` | 輸出 | `[DOUT_KWIDTH-1:0]` |
| `o_axis_tuser` | 輸出 | `[VP_COUNT-1:0]` |
| `i_axis_tready` | 輸入 | `[VP_COUNT-1:0]` |

</details>

被誰使用：[`HOLOLINK_top`](../README.md)（`packetizer_top_inst`）
