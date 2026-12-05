**RAM 組織**（[L69–L134](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L69-L134)）：設定分成三組，每組由若干個 32-bit × 16 列的分散式 RAM 組成，依序排成 `[CLEAR][SORT][VP]`。`pack_ram_addr[15:4]` 是 RAM 編號，`[3:0]` 是列號。

| 組 | 每列位元數 | 讀取時機 |
|---|---|---|
| CLEAR（cycle select） | `(DIN_WIDTH / SORT_RESOLUTION) × ⌈log2(NUM_CYCLES + 1)⌉` | 取 `ram_addr_pipe[PACK_PIPE_COUNT − 1]`，`pipe[0]` 已晚 1 拍，所以實際延遲 `PACK_PIPE_COUNT` 拍（與排序網路輸出對齊） |
| SORT | `CTRL_WIDTH_SORT × NUM_CYCLES` | 目前列號（選擇訊號隨資料在排序網路中一起前進） |
| VP | `CTRL_WIDTH_VP × VP_COUNT` | 同 CLEAR，延遲 `PACK_PIPE_COUNT` 拍 |

各板級的實際配置（由參數計算，並與 testbench 的 `pack_vp_ram_index()` 公式一致）：

| 板級 / SIF | DIN / RES / VP_SIZE / NUM_CYCLES / VP | 排序開關 | 級數 | 管線 | CLEAR / SORT / VP RAM 數 | 總 RAM | 完整寫入次數 |
|---|---|---|---|---|---|---|---|
| CPNX100 SIF 0、1 | 64 / 2 / 64 / 3 / 2 | 191 | 15 | 4 | 2 / 18 / 1 | 21 | 336 |
| NV MIPI 參考 | 64 / 2 / 64 / 3 / 1 | 191 | 15 | 4 | 2 / 18 / 1 | 21 | 336 |
| Terasic S10（512-bit，預設） | 512 / 16 / 128 / 1 / 4 | 191 | 15 | 4 | 1 / 6 / 1 | 8 | 128 |

（CPNX100 SIF 2 是 32-bit，`SIF_RX_PACKETIZER_EN = 0`，只有 bypass VP。）

**輸入歷史**（[L146–L179](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L146-L179)）：`din_pipe[0..NUM_CYCLES−1]` 是移位暫存器，`adv_pipe = din_valid && (!din_stall || din_wait)` 時前移；`WAIT` 期間即使 stall 也前移，用來累積歷史。

**排序網路**（[L193–L226](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L193-L226)、[L39–L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/odd_even_gen.sv#L39-L86)）：每個歷史拍各一個 `odd_even_gen`。它照 Batcher odd-even merge sort 的結構產生交換點，但每個交換點由一個設定位元控制，而不是比較大小。任何排序網路在適當的「比較結果」下都能實現任意置換，所以這是一個可實現任意置換的網路。每 3 級插一級暫存器；`bypass`（beat 的 `tuser[0]`）隨管線前進，為 1 時所有交換點不動作。

**Cycle select**（[L213–L217](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L213-L217)）：每個 `SORT_RESOLUTION` 寬的輸出單位，從第 `cycle_sel − 1` 個歷史拍的排序結果取值；`cycle_sel = 0` 輸出 0。bypass beat 直接取第 0 拍的排序結果。

**VP 寫入**（[L237–L277](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L237-L277)）：

| 條件 | `vp_ctrl` |
|---|---|
| `CTRL_WIDTH_VP == 2` 且 `W_USER > 2` | `commit = (tuser[3:2] == VP 編號)`；bypass beat 一律寫 VP 0 |
| `duplicate = 1` | `'b1`（數值 1，不是全 1）= `{select = 0, commit = 1}`：每個 VP 都寫入 slice 0，也就是和 VP 0 相同的資料 |
| bypass beat | VP 0 寫 `{select = 0, commit = 1}` |
| 其他 | VP RAM 該列的值 |

bypass 的副作用：`VP_SIZE < DIN_WIDTH` 時，bypass beat 只把 `din[VP_SIZE−1:0]` 寫進 VP 0，上半部被丟掉。testbench 的 `program_packetizer_passthrough()` 為此特別寫了一個「每個輸入 beat 分 `DIN/VP_SIZE` 列依序寫出」的 pattern 來取代 bypass。

## 注意事項

### DP-5

**中**｜`latency_cnt` 只有 3 bit，`latency ≥ 9` 時 FSM 停在 `WAIT`

- 觸發條件：軟體設定 `pack_ctrl[27:24] ≥ 9`；host 目前固定 1
- 確認方法：R
- 建議修正：見 F-3（見下方）
- 定向測試 S4 `dt_packetizer_latency`（系統）：激勵：passthrough 設定，`pack_ctrl[27:24]` = 8 與 9，送一個 frame；判斷：packetizer 不停在 `PACK_WAIT`，frame 完整；在 `41cecaa` 上預期：8 通過、9 失敗

#### 修正草稿 F-3：packetizer `latency_cnt` 寬度

[packetizer_top.sv#L117](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_top.sv#L117)：

```diff
-logic [2:0]          latency_cnt;
+logic [3:0]          latency_cnt;   // must cover reg_latency[3:0]
```

合法範圍變成 0–15。若要保留 3 bit，至少在 host 端限制 `latency ≤ 8`。

### DP-6

**低**｜`last_buf` 只用 VP 0 的 `tlast`（`out_is_last = o_axis_tvalid[0] && o_axis_tlast[0] && ...`）遞減；只用 VP 1 以上時每個 frame 只加不減，2 個 frame 後 `last_tready = 0`，SIF 輸入永久停住

- 觸發條件：`tuser[3:2]` 分流且 VP 0 沒有流量
- 確認方法：R
- 建議修正：對每個 VP 各自追蹤，或改成 OR 所有啟用 VP 的 `tlast`

### DP-7

**低**｜串流中寫設定 RAM 會打亂當前 line 的排程

- 觸發條件：串流進行中改 pattern
- 確認方法：R
- 建議修正：軟體規範：先停 VP 再改；或加 shadow RAM，在 SOF 切換

### DP-8

**中**｜VP FIFO 不反壓；`dp_pkt_top` 長時間不讀某個 VP 時整個 SIF 輸入被停住

- 觸發條件：某個 VP 的 host 不接收（`vp_mask` 移除後仍有資料）
- 確認方法：R
- 建議修正：被停用的 VP 改成直接丟棄而不是停住共用的 `pack_tready`
- 定向測試 S13 `dt_vp_unserved_stall`（系統（`SENSOR_RX_IF_INST`，sensor 0 至少 2 個 VP））：激勵：pass-through pattern 同時寫進 VP 0 與 VP 1 的欄位，host 0 的 `vip_mask` 只留 VP 0，送 `nframes` 個 frame；判斷：VP 0 送出 `nframes` 個 frame 結尾；在 `41cecaa` 上預期：VP 1 的 FIFO 快滿後共用的 `pack_tready` 停住，VP 0 也停，失敗

### NT-5

**註**｜`PACK_DELAY` 死碼；暫存器跨到 SIF 時脈而非 HIF
