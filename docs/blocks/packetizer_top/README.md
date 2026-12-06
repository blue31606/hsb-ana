# `packetizer_top`

位置：[`HOLOLINK_top`](../README.md) › **`packetizer_top`**（`packetizer_top_inst`）

`PACKETIZER_ENABLE`（每個 SIF 的合成參數）三選一：**2 = static**（`packetizer_static_inst`，合成時決定的固定 pattern，執行時用 `pack_scratch` 選）、**1 = programmable**（`packetizer_inst`，排序網路加設定 RAM，可做任意位元重排）、**0 = bypass**（`bypass_vp`，資料不重排直接寫 VP，只有 VP 0 或 `duplicate` 複製）。三種模式共用本層的輸入接收、SOF 偵測、背壓與排程 FSM；VP（`virtual_port`）在 static / programmable 時包在子模組裡，bypass 時直接在本層。programmable 模式怎麼用 `pack_ctrl` 與 CLEAR / SORT / VP RAM 排程，見 [packetizer](packetizer.md) 的細節圖。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv)（601 行）。分類：封包資料路徑。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![packetizer_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

圖中標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見本頁「條件分支」。

## 細節

| 頁面 | 內容 |
|---|---|
| [輸入接收・SOF 偵測・背壓](packetizer_top-rx.md) | 接收 SIF 的 beat：偵測 frame 的第一拍（SOF）、追蹤 `pkt_active` 與 `last_buf`（已進入 VP 的 frame 結尾數）… |
| [暫存器](packetizer_top-regs.md) | `u_reg_map` 的位址與用途；總表 6 個暫存器 |

## 說明

每個 SIF RX 一份。把感測器時脈下的 AXIS 串流（例如 MIPI CSI-2 RX 的輸出）在位元層級重新排列，拆成一或多個 Virtual Port（VP），跨到 HIF 時脈後交給 `dp_pkt_top`。排程可把感測器的打包格式（例如 RAW10、RAW12）重新排列，並可把同一條感測器串流分到多個 VP。

| 檔案 | 行數 | 功能 |
|---|---|---|
| [`packetizer_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv) | 600 | 暫存器、排程狀態機、模式選擇 |
| [`packetizer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv) | 279 | 可程式化資料路徑：設定 RAM、排序網路、VP |
| [`packetizer_static.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv) | 254 | 固定 pattern 資料路徑：查表式位元路由 |
| [`packetizer_pkg.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_pkg.sv) | 121 | 固定 pattern catalog（自動產生） |
| [`odd_even_gen.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv) | 90 | Batcher odd-even merge 排序網路（當作可程式化置換網路用） |
| [`virtual_port.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv) | 257 | VP：位元累積、跨時脈 FIFO |

實例：[`HOLOLINK_top.sv#L1482`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1482)。### 參數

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

- **`buf_rd_req`**（[L456–L460](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L456-L460)）：`WAIT2` / `PATTERN` / `PAD` 與 `DELAY` 不讀；上一拍 VP 快滿（`r_pack_tready = 0`）不讀；`IDLE` 一律讀；其他狀態只在 `ld_nxt` 為 1 時讀。最後 `o_axis_tready = last_tready & buf_rd_req`（[L598](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L598)）。`o_axis_tready` 由 `ld_nxt && i_axis_tvalid` 決定，與 `i_axis_tvalid` 有組合關係。
- **列計數**（[L344–L370](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L344-L370)）：`ram_sos`（`IDLE` 且這拍沒收 beat、或 `latency ≠ 0`）把列號歸 0 並重新載入 `ld_shift = ld_arr`；`ram_advance` 時列號加 1、`ld_shift` 右移；列號 ≥ `max_addr` 時繞回 0。**APB 寫 RAM 也會把列號設成 `pack_ram_addr[3:0]`**（[L353–L356](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L353-L356)），所以串流進行中寫 RAM 會打亂排程。
- **`pack_dvalid`**（[L394–L397](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L394-L397)）：送進資料路徑的有效旗標。`IDLE` 時 = `buf_rd_val`（包括 bypass beat，IDLE 是 bypass 的主要路徑）；PAD 類狀態一律有效（輸出 0 或歷史資料）；`DELAY` 為 0；其他狀態 = 讀到非 bypass beat，或這一列不讀輸入（`!ld_nxt`，用歷史產生輸出）。
- **`pack_stall`**（[L390](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L390)）：上一列不讀輸入，資料路徑的歷史暫存器不前移。
- **`cnt`**（[L463–L468](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L463-L468)）：每條 line 的輸出拍數，用來決定補齊長度。`PAD_CYCLES = 64 / (DIN_WIDTH / 8)`（[L68–L71](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L68-L71)）：64-bit 輸入時 8 拍；`DIN_WIDTH ≥ 512` 時 `NO_PAD`。

下圖是 host 軟體 `Csi10ToPacked10` 使用的 RAW10 排程：每 16 列有 1 列不讀輸入，所以每 15 個輸入 beat（120 byte）產生 16 個輸出 beat（128 byte）。

![packetizer RAW10 排程](../timing/packetizer_raw10.svg)

#### 3. 設定 RAM 寫入

| 步驟 | 時脈 | 原始碼 |
|---|---|---|
| APB 寫 offset 0x08（`pack_ram_data`）且 `pready` → `wr_en` | APB | [L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L140) |
| `wr_en` 先在 APB 時脈打一拍 | APB | [L145–L153](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L145-L153) |
| 3 級 `data_sync` 到 SIF 時脈；`wr_en_fall` 偵測同步後脈衝的**下降緣** | SIF | [L155–L175](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L155-L175)、[L590](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L590) |
| `ram_addr = {pack_ram_addr[15:4], ram_rd_addr}`：上半選 RAM 區塊、下半是列號（寫入時列號已被設成 `pack_ram_addr[3:0]`） | SIF | [L591–L592](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L591-L592) |

`wr_en_r` 是 1 個 APB 時脈寬的脈衝，經 `data_sync` 送到 SIF 時脈。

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

基底 `0x0100_0000 + SIF × 0x1_0000`（[all-registers.md](../system/registers.md#區塊總覽)）。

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

## 參數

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

## 各 instance 的設定

上層實例化時覆寫的參數（沒列的用預設值）：

| 上層 | instance | 覆寫的參數 |
|---|---|---|
| [`HOLOLINK_top`](../README.md) | [`packetizer_top_inst`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1495) | `DIN_WIDTH = SIF_RX_WIDTH[i]`、`DOUT_WIDTH = `HOST_WIDTH`、`W_USER = `DATAUSER_WIDTH`、`SORT_RESOLUTION = PACK_SORT_RESOLUTION`、`VP_COUNT = PACK_VP_COUNT`、`VP_SIZE = PACK_VP_SIZE`、`MIXED_VP_SIZE = PACK_MIXED_VP_SIZE`、`DYNAMIC_VP = PACK_DYN_VP`、`NUM_CYCLES = PACK_NUM_CYCLES`、`PACKETIZER_ENABLE = SIF_RX_PACKETIZER_EN[i]`、`PATTERN_MASK = PACK_PATTERN_MASK`、`MTU = `HOST_MTU` |

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `u_reg_map` | [`s_apb_reg`](../lib/s_apb_reg.md) |  | [L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L86-L90) |
| `u_wr_en_sync` | [`data_sync`](../lib/data_sync.md) |  | [L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L155-L159) |
| `u_sof_sync` | [`pulse_sync`](../lib/pulse_sync.md) |  | [L224](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L224) |
| `u_eof_sync` | [`pulse_sync`](../lib/pulse_sync.md) |  | [L233](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L233) |
| `packetizer_static_inst` | [`packetizer_static`](packetizer_static.md) | if `gen_static_pack_inst`（PACKETIZER_ENABLE == 2） | [L483](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L483-L489) |
| `packetizer_inst` | [`packetizer`](packetizer.md) | if `gen_pack_inst`（PACKETIZER_ENABLE） | [L518](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L518-L531) |
| `bypass_vp` | [`virtual_port`](virtual_port.md) | else `gen_bypass_vp`；for（j<VP_COUNT） | [L559](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L559-L566) |

<details><summary>連線明細</summary>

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

## 埠

<details><summary>21 個埠</summary>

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

## 被誰使用

- [`HOLOLINK_top`](../README.md)：`packetizer_top_inst`
