# `axis_checker`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`axis_checker`](axis_checker.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`axis_checker`](axis_checker.md)。

## 概要

逐封包計算 byte 數：每個成交的 beat（`tvalid && tready`）把 `tkeep` 裡 1 的個數加進 `byte_count`，遇到 `tlast` 時清為 0 重新開始。`byte_count_nxt` 是加上本拍之後的值，供檢查邏輯在 `tlast` 那拍比對封包長度。只用在模擬 / 除錯檢查。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `axis_*（輸入埠）` | `axis_tdata`、`axis_tlast`、`axis_tuser`、`axis_tvalid` |
| → | `其他（輸出埠）` | `byte_count` |

### 原始碼

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_checker.sv)）

```systemverilog
L35   assign byte_count_nxt = (byte_count + $countones(axis_tkeep));

L37   always@ (posedge clk) begin
L38      if(rst) begin
L39         byte_count <= 'd0;
L40      end
L41      else begin
L42         if(axis_tvalid && axis_tready) begin
L43            if(axis_tlast) begin
L44               byte_count <= 'd0;
L45            end
L46            else begin
L47               byte_count <= byte_count_nxt;
L48            end
L49         end
L50      end
L51   end
```

行號連結：[L35](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_checker.sv#L35-L35)、[L37](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_checker.sv#L37-L51)

</details>
