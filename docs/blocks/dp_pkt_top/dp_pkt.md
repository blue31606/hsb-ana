# `dp_pkt`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv)（262 行）。上層：[`dp_pkt_top`](README.md)（`dp_data_inst`）。行為說明見 [dp_pkt_top](../../modules/dp_pkt_top.md)。

```mermaid
flowchart LR
  in0(["i_axis_*"])
  in1(["其他"])
  lg_logic{{"本層邏輯"}}
  n0["frame_crc_inst<br/>lfsr_hc"]
  out4(["o_*"])
  out5(["o_axis_*"])
  out6(["其他"])
  in0 -->|"axis"| lg_logic
  in0 -->|"axis"| out5
  in1 -->|"axis +4"| lg_logic
  lg_logic -->|"axis +1"| n0
  lg_logic -->|"axis"| out4
  lg_logic -->|"axis"| out5
  lg_logic -.->|"6 條訊號"| out6
  n0 -.->|"crc_out"| lg_logic
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `frame_crc_inst` | `lfsr_hc` |  | [L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt.sv#L218-L220) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `frame_crc_inst` | `本層邏輯` | crc_out | `crc_out` |
| `i_axis_*（輸入）` | `o_axis_*（輸出）` | axis | `o_axis_tdata` |
| `i_axis_*（輸入）` | `本層邏輯` | axis | `i_axis_tlast` |
| `其他（輸入）` | `本層邏輯` | axis +4 | `i_crc`、`i_gnt_idx`、`i_pkt_len`、`i_pkt_len_en`、`i_tlast_done` |
| `本層邏輯` | `frame_crc_inst` | axis +1 | `crc_axis_tdata`、`crc_in` |
| `本層邏輯` | `o_axis_*（輸出）` | axis | `o_axis_tkeep`、`o_axis_tlast`、`o_axis_tvalid` |
| `本層邏輯` | `其他（輸出）` | 6 條訊號 | `o_crc`、`o_crc_idx`、`o_crc_valid`、`o_hif_not_busy_soon`、`o_unsync`、`o_unsync_cnt` |
| `本層邏輯` | `o_*（輸出）` | axis | `o_tlast` |

</details>
