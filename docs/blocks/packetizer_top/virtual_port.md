# `virtual_port`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/packetizer/virtual_port.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv)（258 行）。上層：[`packetizer`](packetizer.md)（`vp_inst`）、[`packetizer_static`](packetizer_static.md)（`u_vp`）、[`packetizer_top`](README.md)（`bypass_vp`）。

一個 Virtual Port：依 `{select, commit}` 把 `din[select × VP_SIZE +: VP_SIZE]` 寫進 `axis_buffer`（雙時脈 FIFO，SIF → HIF），輸出端在 FIFO 還是 almost empty、又沒有 frame 結尾時先不放行，讓 `dp_pkt` 取資料時不會斷流。

[![virtual_port block view](virtual_port.svg)](virtual_port.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_in_is_last_sync` | `pulse_sync` |  | [L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L198) | [pulse_sync](../lib/pulse_sync.md) |
| `axis_buffer` | `axis_buffer` |  | [L210](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/packetizer/virtual_port.sv#L210-L220) | [axis_buffer](../lib/axis_buffer.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `axis_buffer` | `其他（輸出）` | almost_full, is_empty | `almost_full`、`is_empty` |
| `其他（輸入）` | `寫入選擇` | 3 條訊號 | `ctrl`、`din`、`din_valid` |
| `din_*（輸入）` | `寫入選擇` | axis | `din_tlast` |
| `axis_buffer` | `輸出閘控` | fifo_aempty, fifo_full | `fifo_aempty`、`fifo_full` |
| `u_in_is_last_sync` | `輸出閘控` | in_is_last_sync | `in_is_last_sync` |
| `axis_buffer` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tlast`、`o_axis_tvalid` |
| `寫入選擇` | `axis_buffer` | axis | `din_tlast_r`、`vp_wr_data`、`wr_en` |
| `寫入選擇` | `u_in_is_last_sync` | in_is_last | `in_is_last` |
| `輸出閘控` | `o_axis_*（輸出）` | axis | `o_axis_tkeep`、`o_axis_tuser` |

</details>
