# `dp_pkt_ts`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv)（203 行）。上層：[`dp_pkt_top`](README.md)（`u_dp_pkt_ts`）。行為說明見 [lib](../../modules/lib.md)。

[![dp_pkt_ts block view](dp_pkt_ts.svg)](dp_pkt_ts.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_fifo` | `reg_fifo` |  | [L50](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L50-L53) |  |
| `u_priority_arb` | `priority_arb` |  | [L119](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L119-L121) |  |
| `u_dp_ram` | `dp_ram` |  | [L177](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_ts.sv#L177-L183) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_fifo` | `u_dp_ram` | ptp | `ptp` |
| `u_reg_fifo` | `本層邏輯` | fifo_dval, fifo_empty | `fifo_dval`、`fifo_empty` |
| `u_priority_arb` | `本層邏輯` | gnt | `gnt` |
| `其他（輸入）` | `u_reg_fifo` | i_ptp, i_req | `i_ptp`、`i_req` |
| `其他（輸入）` | `u_dp_ram` | i_ptp_sel | `i_ptp_sel` |
| `其他（輸入）` | `本層邏輯` | i_ram_rd | `i_ram_rd` |
| `u_dp_ram` | `其他（輸出）` | o_ptp | `o_ptp` |
| `本層邏輯` | `u_priority_arb` | arb_req | `arb_req` |
| `本層邏輯` | `u_reg_fifo` | fifo_rd | `fifo_rd` |
| `本層邏輯` | `u_dp_ram` | 4 條訊號 | `lsb_rd`、`lsb_wr`、`ram_wr`、`ram_wr_addr` |

</details>
