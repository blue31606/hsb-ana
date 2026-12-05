# `packetizer_static`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/packetizer_static.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv)（255 行）。上層：[`packetizer_top`](README.md)（`packetizer_static_inst`）。

[![packetizer_static block view](packetizer_static.svg)](packetizer_static.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_vp` | `virtual_port` | for `gen_vp`（vp_idx < VP_COUNT） | [L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/packetizer_static.sv#L225-L232) | [virtual_port](virtual_port.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `其他（輸入）` | `本層邏輯` | 8 條訊號 | `din`、`din_bypass`、`din_stall`、`din_valid`、`din_wait`、`duplicate`、`pattern_cycle`、`pattern_select` |
| `din_*（輸入）` | `本層邏輯` | axis | `din_tlast` |
| `u_vp` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_vp` | `其他（輸出）` | vp_almost_full, vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `本層邏輯` | `u_vp` | axis +3 | `din_tlast_pipe`、`din_valid_pipe`、`sort_dout`、`vp_ctrl` |
| `本層邏輯` | `其他（輸出）` | 4 條訊號 | `pattern_latency`、`pattern_ld_arr`、`pattern_max_addr`、`pattern_supported` |

</details>
