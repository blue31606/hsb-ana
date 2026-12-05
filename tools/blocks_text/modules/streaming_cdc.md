[streaming_cdc.sv#L16–L144](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L16-L144)：給持續變化的值（PTP 時間）用。

| 部分 | 行為 |
|---|---|
| FIFO | `dc_fifo_stub`，深度 16、almost full 7；目的端只要非空就讀 |
| 來源較慢（`SRC_FREQ ≤ DST_FREQ`） | 每個來源時脈都寫一筆 |
| 來源較快 | 8-bit 相位累加器把寫入速率壓到目的端頻率的 99 % 以下，例如 PTP 100.45 MHz → APB 19.53 MHz：`PHASE_INCREMENT = 49`，寫入速率 = 49/256 × 100.45 ≈ 19.23 MHz |
| 起動 | 目的端離開 reset 後的 `dst_ready` 同步回來源端才開始寫 |

因為寫入速率永遠不超過讀出速率，FIFO 幾乎保持空的。一筆值從寫入到出現在 `o_dst_data` 的路徑（R）：來源端寫入同一拍更新 `wr_gray` → 目的端兩級同步（`SYNC_DEPTH = 2`）→ `rdcount_nxt` 不為 0，下一拍 `empty` 清除（[dc_fifo_generic.sv#L296–L302](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L296-L302)）→ `fifo_rd_en = !fifo_empty`（[streaming_cdc.sv#L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/streaming_cdc.sv#L142)）→ 下一拍 `dout` 與 `dval`。共 3 個完整目的端時脈，加上寫入到第一個目的端邊緣的 0–1 個時脈，也就是 **3–4 個目的端時脈**；此外 `o_dst_data` 在兩次更新之間保持不變，來源較慢時最多再舊 1 個來源時脈（來源較快、經相位累加器降速時最多再舊 ⌈256 / `PHASE_INCREMENT`⌉ 個來源時脈）。（[PT-7](@/system/issues.md)）

| 板級 | 目的端（HIF） | CDC 固定延遲 | 加上取樣保持（PTP 時脈） |
|---|---|---|---|
| CPNX100 / NV MIPI | 156.25 MHz | 19.2–25.6 ns | 19.2–35.6 ns |
| MPF200 | 156.25 MHz | 19.2–25.6 ns | 19.2–35.2 ns |
| PYNQ RFSoC | 322.27 MHz | 9.3–12.4 ns | 9.3–22.4 ns |
| Terasic S10 | 201.42 MHz | 14.9–19.9 ns | 14.9–29.8 ns |

RTL 沒有補償這段延遲；`dp_pkt_top` 的 metadata 與 CoE 時間戳都取自這個值。

## 注意事項

### PT-7

**低**｜HIF 端的 PTP 時間固定晚 3–4 個 HIF 時脈（10G 板級 19.2–25.6 ns、S10 14.9–19.9 ns、PYNQ 9.3–12.4 ns），再加最多 1 個 PTP 時脈的取樣保持；沒有補償

- 觸發條件：需要數十 ns 以下精度的應用
- 確認方法：R
- 建議修正：在 HIF 端加上固定補償值（可由暫存器設定）
