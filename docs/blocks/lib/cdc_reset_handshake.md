# `cdc_reset_handshake`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](../ptp_top/README.md) › [`pulse_sync`](pulse_sync.md) › **`cdc_reset_handshake`**（`u_cdc_reset_handshake`）

原始碼：[`fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv)（142 行）。分類：時間・同步・reset。圖的顏色與畫法見[圖的讀法](../system/reading.md)；要自由縮放與點擊換頁，下載 [`viewer.html`](../viewer.html) 用瀏覽器開啟。

## 方塊圖

[![cdc_reset_handshake block view](cdc_reset_handshake.svg)](cdc_reset_handshake.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 細節

| 頁面 | 內容 |
|---|---|
| [本層邏輯](cdc_reset_handshake-logic.md) | 讓跨時脈元件的兩端都確定對方已離開 reset 才開始動作的四步握手。 |

## 說明

[cdc_reset_handshake.sv#L36–L141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L36-L141)：確認兩端都經過 reset。目的端離開 reset 後送 `dest_ack`；來源端只有在自己 reset 過（`src_gate` 只在 `src_rst` 時清 0）才回 `src_ready`；目的端看到後設 `dest_ready`。只有一端 reset 時握手不會完成，對應的 FIFO / 脈衝同步器保持停用，而不是用不一致的狀態繼續工作。

## 運作

讓跨時脈元件的兩端都確定對方已離開 reset 才開始動作的四步握手。目的端離開 reset 後、看不到來源端 ready 時先送 `dest_ack`；來源端（經同步）看到 ack 就送 `src_ready`；目的端看到 `src_ready` 時設 `dest_ready`（= `o_dst_init_done`）並收回 ack；來源端看到 `dest_ready` 後收回 `src_ready`，並得到自己的 init_done。`src_gate` / `dest_gate` 確保每個步驟只做一次。FIFO、pulse_sync 等用它避免一端還在 reset 時另一端就開始寫或讀。

## Instance

| Instance | Module | 所在區塊 | 原始碼 |
|---|---|---|---|
| `dst_ack_to_src_sync` | [`data_sync`](data_sync.md) |  | [L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L62-L66) |
| `dst_ready_to_src_sync` | [`data_sync`](data_sync.md) |  | [L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L73-L77) |
| `src_ready_to_dst_sync` | [`data_sync`](data_sync.md) |  | [L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/cdc_reset_handshake.sv#L109-L113) |

<details><summary>連線明細</summary>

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

## 埠

| 埠 | 方向 | 寬度或型別 |
|---|---|---|
| `src_clk` | 輸入 | 1 |
| `src_rst` | 輸入 | 1 |
| `dst_clk` | 輸入 | 1 |
| `dst_rst` | 輸入 | 1 |
| `o_src_init_done` | 輸出 | 1 |
| `o_dst_init_done` | 輸出 | 1 |

## 被誰使用

- [`dc_fifo_generic`](dc_fifo_generic.md)：`u_cdc_reset_handshake`
- [`pulse_sync`](pulse_sync.md)：`u_cdc_reset_handshake`
