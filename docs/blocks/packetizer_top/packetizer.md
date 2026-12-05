# `packetizer`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv)（280 行）。上層：[`packetizer_top`](README.md)（`packetizer_inst`）。行為說明見 [packetizer](../../modules/packetizer.md)。

programmable 模式（`PACKETIZER_ENABLE = 1`）的資料路徑。輸入先存進 `NUM_CYCLES` 拍的歷史，每個歷史拍各有一個 `sort_inst`（odd_even_gen）做位元置換，交換點由設定 RAM 的 SORT 組控制；cycle select 從各拍的排序結果取值，再依 VP RAM 的 select / commit 寫進 `vp_inst`。設定 RAM 依序是 CLEAR、SORT、VP 三組。

[![packetizer block view](packetizer.svg)](packetizer.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節：programmable 模式怎麼排：pack_ctrl 與 CLEAR / SORT / VP RAM

排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 `PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 [packetizer_raw10](../../timing/packetizer_raw10.svg)。

[![programmable 模式怎麼排：pack_ctrl 與 CLEAR / SORT / VP RAM](packetizer_prog.svg)](packetizer_prog.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `sort_inst` | `odd_even_gen` | if（SORT_ENABLE == 1）；for `sort_inst_gen`（k1<NUM_CYCLES） | [L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L196-L203) |  |
| `vp_inst` | `virtual_port` | for `VP`（i<VP_COUNT） | [L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer.sv#L249-L257) | [virtual_port](virtual_port.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `輸入歷史 din_pipe` | 4 條訊號 | `din`、`din_stall`、`din_valid`、`din_wait` |
| `其他（輸入）` | `設定 RAM` | 3 條訊號 | `ram_addr`、`ram_wr`、`ram_wr_data` |
| `din_*（輸入）` | `輸入歷史 din_pipe` | axis | `din_tlast`、`din_tuser` |
| `其他（輸入）` | `vp_inst` | vp_ctrl | `vp_ctrl` |
| `vp_inst` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `sort_inst` | `vp_inst` | sort_dout | `sort_dout` |
| `vp_inst` | `其他（輸出）` | vp_almost_full, vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `輸入歷史 din_pipe` | `vp_inst` | axis +1 | `din_tlast_pipe`、`din_valid_pipe` |
| `輸入歷史 din_pipe` | `sort_inst` | sort_din, tuser_pipe | `sort_din`、`tuser_pipe` |
| `設定 RAM` | `sort_inst` | sort_sel | `sort_sel` |

</details>
