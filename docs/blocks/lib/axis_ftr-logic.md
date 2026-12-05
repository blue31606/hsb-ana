# `axis_ftr`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`roce_icrc`](roce_icrc.md) › [`axis_ftr`](axis_ftr.md) › **本層邏輯**

本模組自己的 always / assign 邏輯（方塊圖上的黃色六角形）。

[![本層邏輯](axis_ftr-logic.svg)](axis_ftr-logic.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_ftr` |

## 原始碼

用到上面訊號的 assign / always，逐行列出（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv)）：

```systemverilog
L122  always_comb begin
L123    ftr = '0;
L124    if (((append_state == APPEND_IDLE) || (append_state == APPEND_WAIT)) && i_axis_rx_tlast && i_ftr_en) begin
L125      ftr = i_ftr << (idx << 3);
L126    end
L127    else if (append_state == APPEND_FTR) begin
L128      ftr = i_ftr >> (r_idx << 3);
L129    end
L130  end
```

行號連結：[L122](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_axis/axis_ftr.sv#L122-L130)
