# `eth_pkt`

要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`](../viewer.html)（單一檔案，含全部的圖），用瀏覽器開啟。

圖例：資料由左往右流，左邊是本模組的輸入埠、右邊是輸出埠（灰色圓角框），線只有水平與垂直兩種走向。藍色雙框是本身還有子 instance 的模組，白框是葉節點，方框內第一行是 instance 名稱、第二行是 module；虛線外框是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；黃色六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解。黑色粗線是 axis（標籤的 +N 是同一對 instance 之間另外的 N 條訊號），藍線是 APB，棕線是人工註解補上的控制關係；其他訊號都列在下方「連線明細」，圖上只在它是兩個區塊之間唯一的關係時畫成灰色細虛線（同一組只畫一條）。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv)（385 行）。上層：[`HOLOLINK_top`](../README.md)（`u_eth_pkt`）。行為說明見 [eth_pkt](../../modules/eth_pkt.md)。

每個 host 埠一份，封包進 MAC 前的最後一級：`u_data_cmd_arb` 以封包為單位做 6 埠固定優先權仲裁（0 DP、1 PTP、2 ACK、3 LS、4 PAUSE、5 Bridge），`u_vlan_add` 依 `tuser` 插入 VLAN。

[![eth_pkt block view](README.svg)](README.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節：VLAN 怎麼插入

每個來源用自己的 `tuser`（17 bit：`{插入, TCI}`）決定要不要帶 VLAN；`u_vlan_add`（`axis_insert`）在封包第一拍鎖住這個決定，在 byte 12（兩個 MAC 位址之後）插入 `81 00` 與 TCI，之後的 byte 全部往後移 4 byte。插入點落在第幾拍由 `HOST_WIDTH` 決定，所以 64 bit 與 512 bit 走不同的狀態；原最後一拍放不下時多送一拍。

[![VLAN 怎麼插入](eth_pkt_vlan.svg)](eth_pkt_vlan.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## Instance 與連線

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` |  | [L59](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L59-L64) | [s_apb_reg](../lib/s_apb_reg.md) |
| `u_data_cmd_arb` | `axis_arb` |  | [L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L111-L117) | [axis_arb](../lib/axis_arb.md) |
| `u_arb_axis_reg` | `axis_reg` |  | [L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L218-L220) |  |
| `u_vlan_add` | `axis_insert` | else | [L258](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L258-L262) |  |
| `u_ins_axis_reg` | `axis_reg` | else | [L281](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L281-L283) |  |
| `assert_input_axis` | `axis_checker` | `ifdef ASSERT_ON`；for（i < N_INPT）；assertion，不畫 | [L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L322-L334) |  |
| `assert_output_axis` | `axis_checker` | `ifdef ASSERT_ON`；assertion，不畫 | [L357](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/eth_pkt/eth_pkt.sv#L357-L369) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_data_cmd_arb` | `u_arb_axis_reg` | axis | `arb_axis_tdata`、`arb_axis_tkeep`、`arb_axis_tlast`、`arb_axis_tuser`、`arb_axis_tvalid`、`arb_idx` |
| `u_arb_axis_reg` | `u_ins_axis_reg` | axis | `arb_pipe` |
| `u_arb_axis_reg` | `其他（輸出）` | o_del_req_val | `o_del_req_val` |
| `u_ins_axis_reg` | `其他（輸出）` | o_del_req_val | `o_del_req_val` |
| `u_reg_map` | `DP 間隔・MAC 逾時・統計` | ctrl_reg | `ctrl_reg` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `i_axis_*（輸入）` | `u_data_cmd_arb` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid_mux` |
| `u_vlan_add` | `u_ins_axis_reg` | axis | `ins_axis_tdata`、`ins_axis_tkeep`、`ins_axis_tlast`、`ins_axis_tvalid` |
| `u_ins_axis_reg` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `u_arb_axis_reg` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `u_arb_axis_reg` | `u_vlan_add` | axis +2 | `ins_vlan`、`reg_axis_tdata`、`reg_axis_tkeep`、`reg_axis_tlast`、`reg_axis_tvalid`、`vlan_tag_be` |
| `DP 間隔・MAC 逾時・統計` | `其他（輸出）` | o_pkt_inc, o_ptp_val | `o_pkt_inc`、`o_ptp_val` |
| `DP 間隔・MAC 逾時・統計` | `u_reg_map` | stat_reg | `stat_reg` |

</details>
