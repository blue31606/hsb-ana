# `cdc_reset_handshake`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`pulse_sync`](pulse_sync.md) › **`cdc_reset_handshake`**（`u_cdc_reset_handshake`）

## 功能綜觀

確認跨時脈的兩端都已離開 reset：雙方互送就緒與確認，完成後才讓 FIFO 或脈衝同步器開始運作。

原始碼：[`fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv)（142 行）。分類：時間・跨時脈・reset。

## 方塊圖

[![cdc_reset_handshake block view](cdc_reset_handshake.svg)](cdc_reset_handshake.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。

## 子區塊

| 子區塊 | 模組 | 功能 |
|---|---|---|
| `dst_ack_to_src_sync` | [`data_sync`](data_sync.md) | 把目的端的確認送回來源時脈。 |
| `dst_ready_to_src_sync` | [`data_sync`](data_sync.md) | 把目的端就緒送回來源時脈，作為 `o_src_init_done`。 |
| `src_ready_to_dst_sync` | [`data_sync`](data_sync.md) | 把來源端就緒送到目的時脈。 |
| 本層邏輯「本層邏輯」 | — | 讓跨時脈元件的兩端都確定對方已離開 reset 才開始動作的四步握手。 |

### `dst_ack_to_src_sync`（data_sync）

把目的端的確認送回來源時脈。

- 輸入來自：本層邏輯「本層邏輯」（dest_ack）
- 輸出送往：本層邏輯「本層邏輯」（dest_ack_sync）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`
- 原始碼：[L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L62-L66)

### `dst_ready_to_src_sync`（data_sync）

把目的端就緒送回來源時脈，作為 `o_src_init_done`。

- 輸入來自：本層邏輯「本層邏輯」（dest_ready）
- 輸出送往：本模組的輸出埠（o_src_init_done）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b0`、`SYNC_DEPTH = 2`
- 原始碼：[L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L73-L77)

### `src_ready_to_dst_sync`（data_sync）

把來源端就緒送到目的時脈。

- 輸入來自：本層邏輯「本層邏輯」（src_ready）
- 輸出送往：本層邏輯「本層邏輯」（src_ready_sync）
- 參數：`DATA_WIDTH = 1`、`RESET_VALUE = 1'b1`、`SYNC_DEPTH = 2`
- 原始碼：[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L109-L113)

### 本層邏輯「本層邏輯」

讓跨時脈元件的兩端都確定對方已離開 reset 才開始動作的四步握手。目的端離開 reset 後、看不到來源端 ready 時先送 `dest_ack`；來源端（經同步）看到 ack 就送 `src_ready`；目的端看到 `src_ready` 時設 `dest_ready`（= `o_dst_init_done`）並收回 ack；來源端看到 `dest_ready` 後收回 `src_ready`，並得到自己的 init_done。`src_gate` / `dest_gate` 確保每個步驟只做一次。`dc_fifo_generic`、`pulse_sync` 等以它的 init_done 作為開始動作的條件。

- 輸入來自：`dst_ack_to_src_sync`（dest_ack_sync）；`src_ready_to_dst_sync`（src_ready_sync）
- 輸出送往：`dst_ack_to_src_sync`（dest_ack）；`dst_ready_to_src_sync`（dest_ready）；本模組的輸出埠（o_dst_init_done）；`src_ready_to_dst_sync`（src_ready）
- 詳細說明：[本層邏輯](cdc_reset_handshake-logic.md)

## 參考

<details markdown="1"><summary>連線明細（7）</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `dst_ack_to_src_sync` | `本層邏輯` | dest_ack_sync | `dest_ack_sync` |
| `dst_ready_to_src_sync` | `其他（輸出）` | o_src_init_done | `o_src_init_done` |
| `src_ready_to_dst_sync` | `本層邏輯` | src_ready_sync | `src_ready_sync` |
| `本層邏輯` | `dst_ack_to_src_sync` | dest_ack | `dest_ack` |
| `本層邏輯` | `dst_ready_to_src_sync` | dest_ready | `dest_ready` |
| `本層邏輯` | `其他（輸出）` | o_dst_init_done | `o_dst_init_done` |
| `本層邏輯` | `src_ready_to_dst_sync` | src_ready | `src_ready` |

</details>

<details markdown="1"><summary>埠（6）</summary>

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `src_clk` | 輸入 | 1 |
| `src_rst` | 輸入 | 1 |
| `dst_clk` | 輸入 | 1 |
| `dst_rst` | 輸入 | 1 |
| `o_src_init_done` | 輸出 | 1 |
| `o_dst_init_done` | 輸出 | 1 |

</details>

被誰使用：[`dc_fifo_generic`](dc_fifo_generic.md)（`u_cdc_reset_handshake`）；[`pulse_sync`](pulse_sync.md)（`u_cdc_reset_handshake`）
