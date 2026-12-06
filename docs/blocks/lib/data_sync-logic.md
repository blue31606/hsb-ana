# `data_sync`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`data_sync`](data_sync.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`data_sync`](data_sync.md)。

## 概要

每一個 bit 一條 `SYNC_DEPTH` 級的移位暫存器（`filter_pipe`），輸出取最後一級：標準的多級正反器同步器，給慢變化的單 bit 準靜態訊號跨時脈用。依參數有同步 reset 與非同步 reset 兩種寫法，reset 值是 `RESET_VALUE`。多 bit 匯流排用這個同步時各 bit 可能在不同拍到達，只適合彼此獨立的 bit。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `sync_in` |
| → | `其他（輸出埠）` | `sync_out` |

### 原始碼

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv)）

```systemverilog
L36         always @(posedge clk) begin
L37           if (rst) begin
L38             filter_pipe[s_idx] <= {SYNC_DEPTH{RESET_VALUE}};
L39           end
L40           else begin
L41             filter_pipe[s_idx] <= {filter_pipe[s_idx][SYNC_DEPTH-2:0], sync_in[s_idx]};
L42           end
L43         end

L44         assign sync_out[s_idx] = filter_pipe[s_idx][SYNC_DEPTH-1];

L49         always @(posedge clk or posedge rst) begin
L50           if (rst) begin
L51             filter_pipe[s_idx] <= {SYNC_DEPTH{RESET_VALUE}};
L52           end
L53           else begin
L54             filter_pipe[s_idx] <= {filter_pipe[s_idx][SYNC_DEPTH-2:0], sync_in[s_idx]};
L55           end
L56         end

L57         assign sync_out[s_idx] = filter_pipe[s_idx][SYNC_DEPTH-1];
```

行號連結：[L36](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L36-L43)、[L44](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L44-L44)、[L49](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L49-L56)、[L57](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/data_sync.sv#L57-L57)

</details>
