每個 SIF RX 一份。把感測器時脈下的 AXIS 串流（例如 MIPI CSI-2 RX 的輸出）在位元層級重新排列，拆成一或多個 Virtual Port（VP），跨到 HIF 時脈後交給 `dp_pkt_top`。用途是把感測器的打包格式（RAW10、RAW12 等）轉成 host 好處理的格式，並把同一條感測器串流分到多個目的地。

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`packetizer_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv) | 600 | 暫存器、排程狀態機、模式選擇 |
| [`packetizer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv) | 279 | 可程式化資料路徑：設定 RAM、排序網路、VP |
| [`packetizer_static.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv) | 254 | 固定 pattern 資料路徑：查表式位元路由 |
| [`packetizer_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_pkg.sv) | 121 | 固定 pattern catalog（自動產生） |
| [`odd_even_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv) | 90 | Batcher odd-even merge 排序網路（當作可程式化置換網路用） |
| [`virtual_port.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv) | 257 | VP：位元累積、跨時脈 FIFO |

實例：[`HOLOLINK_top.sv#L1482`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1482)。分析深度：所有 RTL 逐行；pattern catalog 的內容（`packetizer_pkg.sv` 中自動產生的常數）未逐位元檢查。

### 參數

| 參數 | `HOLOLINK_top` 來源 | 說明 |
|---|---|---|
| `DIN_WIDTH` | `SIF_RX_WIDTH[i]` | 感測器輸入寬度 |
| `DOUT_WIDTH` | `HOST_WIDTH` | |
| `PACKETIZER_ENABLE` | `SIF_RX_PACKETIZER_EN[i]` | 0 = bypass、1 = 可程式化、2 = 固定 pattern |
| `VP_COUNT` | `SIF_RX_VP_COUNT[i]` | VP 數（最多 4） |
| `VP_SIZE` | `SIF_RX_VP_SIZE[i]` | 每個 VP 的寫入寬度（bit） |
| `SORT_RESOLUTION` | `SIF_RX_SORT_RESOLUTION[i]` | 排序網路的單位（bit） |
| `NUM_CYCLES` | `SIF_RX_NUM_CYCLES[i]` | 保留幾個輸入 beat 的歷史 |
| `MIXED_VP_SIZE`、`DYNAMIC_VP` | 固定 0 | `HOLOLINK_top` 不啟用 |
| `PATTERN_MASK` | `SIF_RX_PCK_PATTERNS` | 固定 pattern 模式下保留哪些 pattern |
| `W_USER` | `DATAUSER_WIDTH` | 輸入 `tuser` 寬度 |

### 介面

| 方向 | 名稱 | 時脈 | 說明 |
|---|---|---|---|
| in | `i_axis_*` | SIF | 感測器串流。**一個 AXIS 封包 = 一個 frame**；`tuser[0]` = 這個 beat 不經過重排（bypass），`tuser[1]` = line 結束 |
| out | `o_axis_tready` | SIF | |
| out | `o_axis_*[VP_COUNT]` | HIF | 每個 VP 一條 AXIS |
| out | `o_sof[VP_COUNT]` | HIF | frame 開始脈衝（所有 VP 相同） |

### 內部結構

```mermaid
flowchart LR
  IN(["i_axis_*<br/>SIF clk"])
  SCH["排程 FSM<br/>IDLE / WAIT / RUN / PATTERN / PAD / WAIT2"]
  PIPE["輸入歷史<br/>din_pipe[NUM_CYCLES]"]
  subgraph PROG["PACKETIZER_ENABLE = 1"]
    RAM["設定 RAM<br/>16 列 × (cycle_sel + sort_sel + vp_ctrl)"]
    SORT["odd_even_gen × NUM_CYCLES<br/>可程式化置換"]
    CSEL["cycle select<br/>每個輸出單位選歷史中的哪一拍"]
  end
  subgraph STAT["PACKETIZER_ENABLE = 2"]
    MAP["pattern map（常數）<br/>每個輸出 bit ← 歷史中的某個 bit"]
  end
  VP["virtual_port × VP_COUNT<br/>累積 → dual-clock FIFO"]
  OUT(["o_axis_*[VP]<br/>HIF clk"])
  IN --> SCH --> PIPE
  PIPE --> SORT --> CSEL --> VP
  RAM --> SORT & CSEL & VP
  PIPE --> MAP --> VP
  VP --> OUT
```

### 行為

#### 1. 輸入接收與 frame 追蹤（`packetizer_top`）

| 訊號 | 定義 | 原始碼 |
|---|---|---|
| `buf_rd_val` | `i_axis_tvalid && o_axis_tready`：這一拍有 beat 被接收 | [L403](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L403) |
| `pkt_active` | 收到 frame 第一個 beat 後設 1，收到 `tlast` 清 0 | [L212–L214](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L212-L214) |
| `sif_sof` | `tvalid && !pkt_active && tready`：frame 的第一個 beat | [L242](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L242) |
| `last_buf` | 2 bit 計數：SIF 端收到 `tlast` 加 1；VP 0 在 HIF 端送出 `tlast`（經 `pulse_sync` 回來）減 1 | [L211](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L211)、[L221–L240](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L221-L240) |
| `last_tready` | `last_buf` 達 2（或為 1 且這拍又收到 `tlast`）時拉低：最多 2 個 frame 結尾在途 | [L217](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L217) |
| `inp_tuser` / `buf_tuser` | `W_USER < 2` 時補 0；`pack_ctrl[28] = 0` 時強制 `tuser[0] = 1`（整個串流走 bypass） | [L264–L267](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L264-L267) |

`last_buf` 只看 VP 0 的輸出（`out_is_last` 用 `o_axis_tvalid[0]`），所以其他 VP 的 frame 結尾不會釋放這個額度（[L222](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L222)）。

#### 2. 排程 FSM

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

- **`buf_rd_req`**（[L456–L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L456-L460)）：`WAIT2` / `PATTERN` / `PAD` 與 `DELAY` 不讀；上一拍 VP 快滿（`r_pack_tready = 0`）不讀；`IDLE` 一律讀；其他狀態只在 `ld_nxt` 為 1 時讀。最後 `o_axis_tready = last_tready & buf_rd_req`（[L598](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L598)）。注意 `o_axis_tready` 依賴 `i_axis_tvalid`（`ld_nxt && i_axis_tvalid`），這不符合 AXIS「`tready` 不應依賴 `tvalid`」的建議，但不違反規範。
- **列計數**（[L344–L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L344-L370)）：`ram_sos`（`IDLE` 且這拍沒收 beat、或 `latency ≠ 0`）把列號歸 0 並重新載入 `ld_shift = ld_arr`；`ram_advance` 時列號加 1、`ld_shift` 右移；列號 ≥ `max_addr` 時繞回 0。**APB 寫 RAM 也會把列號設成 `pack_ram_addr[3:0]`**（[L353–L356](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L353-L356)），所以串流進行中寫 RAM 會打亂排程。
- **`pack_dvalid`**（[L394–L397](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L394-L397)）：送進資料路徑的有效旗標。`IDLE` 時 = `buf_rd_val`（包括 bypass beat，IDLE 是 bypass 的主要路徑）；PAD 類狀態一律有效（輸出 0 或歷史資料）；`DELAY` 為 0；其他狀態 = 讀到非 bypass beat，或這一列不讀輸入（`!ld_nxt`，用歷史產生輸出）。
- **`pack_stall`**（[L390](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L390)）：上一列不讀輸入，資料路徑的歷史暫存器不前移。
- **`cnt`**（[L463–L468](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L463-L468)）：每條 line 的輸出拍數，用來決定補齊長度。`PAD_CYCLES = 64 / (DIN_WIDTH / 8)`（[L68–L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L68-L71)）：64-bit 輸入時 8 拍；`DIN_WIDTH ≥ 512` 時 `NO_PAD`。

下圖是 host 軟體 `Csi10ToPacked10` 使用的 RAW10 排程：每 16 列有 1 列不讀輸入，所以每 15 個輸入 beat（120 byte）產生 16 個輸出 beat（128 byte）。

![packetizer RAW10 排程](@/timing/packetizer_raw10.svg)

#### 3. 設定 RAM 寫入

| 步驟 | 時脈 | 原始碼 |
|---|---|---|
| APB 寫 offset 0x08（`pack_ram_data`）且 `pready` → `wr_en` | APB | [L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L140) |
| `wr_en` 先在 APB 時脈打一拍（避免同步器取樣組合邏輯 glitch） | APB | [L145–L153](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L145-L153) |
| 3 級 `data_sync` 到 SIF 時脈；`wr_en_fall` 偵測同步後脈衝的**下降緣** | SIF | [L155–L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L155-L175)、[L590](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L590) |
| `ram_addr = {pack_ram_addr[15:4], ram_rd_addr}`：上半選 RAM 區塊、下半是列號（寫入時列號已被設成 `pack_ram_addr[3:0]`） | SIF | [L591–L592](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L591-L592) |

時脈關係的限制（推斷）：`wr_en_r` 只有 1 個 APB 時脈寬。SIF 時脈比 APB 時脈慢時，`data_sync` 可能取樣不到這個脈衝，寫入會遺失。整合時要確認 SIF RX 時脈不低於 APB 時脈（本文件未逐一確認各板級的 SIF 時脈頻率）。

寫入順序：host 軟體與 testbench 都**先寫 `pack_ctrl`，再寫 RAM**（testbench 註解說明原因：每次 RAM 寫入都會把 `ld_arr` 重新載入 `ld_shift`）。

#### 7. SOF

`sif_sof` 經 `pulse_sync` 到 HIF 時脈，所有 VP 共用同一個 `o_sof`（[L224–L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L224-L249)）。`dp_pkt_ts` 用它記錄 frame 開始的 PTP 時間。

#### 8. host 軟體的排程（交叉比對）

`src/hololink/core/packetizer_program.cpp`：

| 程式 | `pack_ctrl` | 解碼 |
|---|---|---|
| `Csi10ToPacked10` | `0x11F1FFF7` | enable、latency 1、`max_addr` F、pad、`ld_arr` 0xFFF7：每 16 列有 1 列（第 3 列）不讀輸入 |
| `Csi12ToPacked12` | `0x11210007` | enable、latency 1、`max_addr` 2、pad、`ld_arr` 0x0007 |
| `disable()` | `0` | `pack_ctrl[28] = 0` → bypass |

`Csi10ToPacked10::get_output_size()` 以「每 120 輸入 byte 產生 128 輸出 byte、line 結尾補完整個循環」計算；`padded_output_size()` 再補到 64 byte（`LINE_PAD_BYTES`），與 RTL 的 `PAD` 狀態一致。

### 暫存器

基底 `0x0100_0000 + SIF × 0x1_0000`（[all-registers.md](@/system/registers.md#區塊總覽)）。

| Offset | 名稱 | 位元 | 說明 |
|---|---|---|---|
| 0x00 | `pack_scratch` | [5:0] | 固定 pattern 模式的 pattern ID |
| 0x04 | `pack_ram_addr` | [15:0] | 設定 RAM 位址 |
| 0x08 | `pack_ram_data` | [31:0] | 寫入即觸發 RAM 寫入 |
| 0x0C | `pack_ctrl` | [15:0] | `ld_arr`（可程式化模式） |
| | | [16] | `pad_enable`：line 補到 64 byte |
| | | [17] | `duplicate`：寫入所有 VP |
| | | [23:20] | `max_addr` |
| | | [27:24] | `latency` |
| | | [28] | 啟用 packetizer（0 = bypass） |
| 0x80 | `pack_tvalid_cnt` | | 輸入 `tvalid` 拍數 |
| 0x84 | `pack_psn_cnt` | | 輸入 frame 數 |

## 注意事項

1. 暫存器的 `s_apb_reg` 跨到 SIF 時脈（`i_pclk = i_sclk`），不是 HIF。（[NT-5](@/system/issues.md)）
2. **`latency` 是 4 bit，但 `latency_cnt` 只有 3 bit**（[L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L117)）。`latency ≥ 9` 時 `latency_cnt == latency − 1` 永遠不成立，FSM 會停在 `WAIT` / `WAIT2`，串流卡住（R：`latency = 9` 時 `latency − 1 = 8` 超出 3-bit 計數的最大值 7；host 軟體只用 latency 1）。合法範圍實際上是 0–8。（[DP-5](@/system/issues.md)）
3. `PACK_DELAY` 狀態沒有進入路徑，是死碼。（[NT-5](@/system/issues.md)）
4. 串流進行中寫設定 RAM 會改變列號與 `ld_shift`，打亂當前 line 的排程；應在串流停止時設定。（[DP-7](@/system/issues.md)）
5. `last_buf` 只追蹤 VP 0 的輸出。只用 VP 1 以上（例如 `tuser[3:2]` 分流且 VP 0 沒有流量）時，`last_buf` 每個 frame 加 1、從不減少，2 個 frame 之後 `last_tready` 一直為 0，`o_axis_tready = last_tready & buf_rd_req`（[L598](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L598)）讓 SIF 輸入永久停住（R）。（[DP-6](@/system/issues.md)）
6. bypass 模式且 `VP_SIZE < DIN_WIDTH` 時，每個 beat 只保留低 `VP_SIZE` bit（見 §4）。
7. VP FIFO 不背壓，溢位保護靠 `almost_full` 提前停讀；若 `dp_pkt_top` 長時間不讀某個 VP，該 SIF 的輸入會被整個停住（所有 VP 共用 `pack_tready`）。（[DP-8](@/system/issues.md)）
