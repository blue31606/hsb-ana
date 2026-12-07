# `data_sync`

位置：[`HOLOLINK_top`](../README.md) › **`data_sync`**（`u_init_done_sync`）

## 功能綜觀

**多級同步器：每個位元一條 `SYNC_DEPTH` 級的移位暫存器，帶合成屬性讓工具把它們放在一起、不做最佳化，用於單一位元或 Gray code 跨時脈。**

## 方塊圖

[![data_sync block view](data_sync.svg)](data_sync.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

**每一個 bit 一條 `SYNC_DEPTH` 級的移位暫存器（`filter_pipe`），輸出取最後一級：標準的多級正反器同步器，給慢變化的單 bit 準靜態訊號跨時脈用。** 依參數有同步 reset 與非同步 reset 兩種寫法，reset 值是 `RESET_VALUE`。多 bit 值經過時各 bit 可能在不同拍到達。

每個 bit 各自同步；多 bit 值在變化的那一拍，目的端各 bit 可能在不同拍更新。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

<details markdown="1"><summary>1 組條件：RST_SYNC</summary>

### `RST_SYNC`

| 值 | RTL 行為 |
|---|---|
| `"TRUE"` | 同步器暫存器使用同步 reset：`always @(posedge clk)` 內判斷 `rst`。 |
| 其他（`"FALSE"`） | 非同步 reset：`always @(posedge clk or posedge rst)`。 |

兩者都是 `SYNC_DEPTH` 級移位，reset 值為 `RESET_VALUE`。

**只改變本模組自己邏輯的條件**：`RST_SYNC == "TRUE"`、以上條件都不成立（`else`）。

設定值：

- `RST_SYNC` 預設 `"TRUE"`
- `bootp` 的 `u_hsb_stat_sync` 傳入 `"TRUE"`
- `dc_fifo_generic` 的 `rd_ptr_sync_inst` 傳入 `RST_SYNC`
- `dc_fifo_generic` 的 `wr_ptr_sync_inst` 傳入 `RST_SYNC`
- `dc_fifo_generic` 的 `rd_ptr_sync_inst` 傳入 `RST_SYNC`
- `dc_fifo_generic` 的 `wr_ptr_sync_inst` 傳入 `RST_SYNC`
- `streaming_cdc` 的 `u_dst_ready_sync` 傳入 `"TRUE"`

</details>

## 相關

被誰使用：[`bootp`](../rx_ls_parser/bootp.md)（`u_hsb_stat_sync`）；[`ctrl_bus_evt_int`](../rx_ls_parser/ctrl_bus_evt_int.md)（`data_glitch_filter`、`fsm_timeout_sync_inst`、`timeout_sync_inst`、`evt_vec_timeout_sync_inst`）；[`ecb_rdwr_ctrl`](../rx_ls_parser/ecb_rdwr_ctrl.md)（`u_apb_stat_sync`、`u_apb_ctrl_sync`、`u_rddata_sync`、`u_cmd_addr_sync`）；[`s_apb_ram`](s_apb_ram.md)（`u_wr_en_sync`、`u_rd_en_sync`、`u_rdy_sync`）；[`axis_buffer`](axis_buffer.md)（`u_pkt_cnt_sync`）；[`cdc_reset_handshake`](cdc_reset_handshake.md)（`dst_ack_to_src_sync`、`dst_ready_to_src_sync`、`src_ready_to_dst_sync`）；[`dc_fifo_generic`](dc_fifo_generic.md)（`rd_ptr_sync_inst`、`wr_ptr_sync_inst`、`rd_ptr_sync_inst`、`wr_ptr_sync_inst`）；[`pulse_sync`](pulse_sync.md)（`src_pulse_to_dst_sync`）；[`streaming_cdc`](streaming_cdc.md)（`u_dst_ready_sync`）；[`packetizer_top`](../packetizer_top/README.md)（`u_wr_en_sync`）；[`tx_stream_buffer`](../tx_stream_buffer/README.md)（`u_afull_seen_sync`、`u_dbg_en_sync`）；[`HOLOLINK_top`](../README.md)（`u_init_done_sync`、`u_eeprom_ip_addr_vld_sync`）
