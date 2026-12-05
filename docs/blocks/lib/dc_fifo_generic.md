# `dc_fifo_generic`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/misc/dc_fifo_generic.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv)（399 行）。上層：[`dc_fifo_stub`](dc_fifo_stub.md)（`u_dc_fifo`）。行為說明見 [lib](../../modules/lib.md)。

[![dc_fifo_generic block view](dc_fifo_generic.svg)](dc_fifo_generic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_cdc_reset_handshake` | `cdc_reset_handshake` | if（RST_SYNC == " "） | [L74](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L74) | [cdc_reset_handshake](cdc_reset_handshake.md) |
| `rd_ptr_sync_inst` | `data_sync` | if（RST_SYNC == " "） | [L209](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L209-L213) |  |
| `wr_ptr_sync_inst` | `data_sync` | if（RST_SYNC == " "） | [L220](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L220-L224) |  |
| `rd_ptr_sync_inst` | `data_sync` | else | [L232](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L232-L236) |  |
| `wr_ptr_sync_inst` | `data_sync` | else | [L243](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dc_fifo_generic.sv#L243-L247) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | din | `din` |
| `其他（輸入）` | `其他（輸出）` | over, under | `over`、`under` |
| `rd_ptr_sync_inst` | `本層邏輯` | rd_gray_wrsync | `rd_gray_wrsync` |
| `rd_ptr_sync_inst` | `本層邏輯` | rd_gray_wrsync | `rd_gray_wrsync` |
| `u_cdc_reset_handshake` | `本層邏輯` | rd_init_done, wr_init_done | `rd_init_done`、`wr_init_done` |
| `wr_ptr_sync_inst` | `本層邏輯` | wr_gray_rdsync | `wr_gray_rdsync` |
| `wr_ptr_sync_inst` | `本層邏輯` | wr_gray_rdsync | `wr_gray_rdsync` |
| `本層邏輯` | `其他（輸出）` | 8 條訊號 | `aempty`、`afull`、`dout`、`dval`、`empty`、`full`、`rdcount`、`wrcount` |
| `本層邏輯` | `rd_ptr_sync_inst` | rd_gray | `rd_gray` |
| `本層邏輯` | `rd_ptr_sync_inst` | rd_gray | `rd_gray` |
| `本層邏輯` | `wr_ptr_sync_inst` | wr_gray | `wr_gray` |
| `本層邏輯` | `wr_ptr_sync_inst` | wr_gray | `wr_gray` |

</details>
