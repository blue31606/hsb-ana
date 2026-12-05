# `packetizer_top`：輸入接收・SOF 偵測・背壓

位置：[`HOLOLINK_top`](../README.md) › [`packetizer_top`](README.md) › **輸入接收・SOF 偵測・背壓**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）：pkt_active・last_buf・pack_tready

接收 SIF 的 beat：偵測 frame 的第一拍（SOF）、追蹤 `pkt_active` 與 `last_buf`（已進入 VP 的 frame 結尾數），VP FIFO 快滿時拉低 `pack_tready` 停止讀入。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `i_axis_*（輸入埠）` | `i_axis_tdata`、`i_axis_tlast`、`i_axis_tuser` |
| ← | `u_eof_sync` | `out_is_last_sync` |
| ← | `packetizer_static_inst` | `w_vp_almost_full`、`w_vp_is_empty` |
| ← | `packetizer_inst` | `w_vp_almost_full`、`w_vp_is_empty` |
| ← | `bypass_vp` | `w_vp_almost_full`、`w_vp_is_empty` |

## 與其他邏輯的關係

| 對象 | 關係 |
|---|---|
| [排程 FSM](packetizer-prog.md) | 收到的 beat（buf_rd_val） |
