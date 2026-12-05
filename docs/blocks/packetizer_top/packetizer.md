# `packetizer`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

顏色、擺放與連線的規則見 [圖的讀法](../README.md#圖的讀法)；每張圖下方也有色票圖例。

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
| `其他（輸入）` | `輸入歷史 din_pipe` | din 等 4 條 | `din`、`din_stall`、`din_valid`、`din_wait` |
| `其他（輸入）` | `設定 RAM` | ram_addr 等 3 條 | `ram_addr`、`ram_wr`、`ram_wr_data` |
| `din_*（輸入）` | `輸入歷史 din_pipe` | din_* | `din_tlast`、`din_tuser` |
| `其他（輸入）` | `vp_inst` | vp_ctrl | `vp_ctrl` |
| `vp_inst` | `o_axis_*（輸出）` | o_axis_* | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `sort_inst` | `vp_inst` | sort_dout | `sort_dout` |
| `vp_inst` | `其他（輸出）` | vp_almost_full、vp_is_empty | `vp_almost_full`、`vp_is_empty` |
| `輸入歷史 din_pipe` | `vp_inst` | din_tlast_pipe_*<br/>＋din_valid_pipe | `din_tlast_pipe`、`din_valid_pipe` |
| `輸入歷史 din_pipe` | `sort_inst` | sort_din、tuser_pipe | `sort_din`、`tuser_pipe` |
| `設定 RAM` | `sort_inst` | sort_sel | `sort_sel` |

</details>
