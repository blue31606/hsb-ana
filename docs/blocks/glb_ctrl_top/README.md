# `glb_ctrl_top`

圖例：藍色雙框是本身還有子 instance 的模組（點了會到它的頁面），白框是葉節點；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；灰色橢圓是本模組的埠；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；粗實線是 axis / APB，灰色虛線是其他訊號，棕色線是人工註解補上的關係。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv)（132 行）。上層：[`HOLOLINK_top`](../README.md)（`u_glb_ctrl`）。行為說明見 [boot_and_reset](../../modules/boot_and_reset.md)。

[![glb_ctrl_top block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動；雙框節點可點，連到該模組的頁面。原始檔：[`README.dot`](README.dot)。

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/glb_ctrl/glb_ctrl_top.sv#L80-L86) | [s_apb_reg](../lib/s_apb_reg.md) |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_reg_map` | `其他（輸出）` | 3 條訊號 | `o_gpio`、`o_gpio_dir`、`o_hsb_ctrl` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `其他（輸入）` | `u_reg_map` | stat_reg | `stat_reg` |

</details>
