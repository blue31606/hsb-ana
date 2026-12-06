# `apb_ff`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`apb_intc_top`](apb_intc_top.md) › [`apb_ff`](apb_ff.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`apb_ff`](apb_ff.md)。

## 概要

把暫存一拍的 APB 請求（`apb_m2s_q`）逐欄位接到輸出 `o_apb_m2s`：`psel`、`penable`、`paddr`、`pwdata`、`pwrite` 都晚一拍送出，用來切斷 APB 匯流排上的長組合路徑。回應方向（`s2m`）在暫存器那段處理，這裡只做請求側的輸出接線。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `APB（輸出埠）` | `o_apb_m2s` |

### 原始碼

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv)）

```systemverilog
L32   always_ff @(posedge i_aclk) begin
L33     if (i_arst) begin
L34       apb_s2m_q <= '{default:0};
L35       apb_m2s_q <= '{default:0};
L36     end
L37     else begin
L38       apb_s2m_q <= i_apb_s2m;
L39       apb_m2s_q <= i_apb_m2s;
L40     end
L41   end

L44   assign o_apb_m2s.psel    = apb_m2s_q.psel   ;

L45   assign o_apb_m2s.penable = apb_m2s_q.penable;

L46   assign o_apb_m2s.paddr   = apb_m2s_q.paddr  ;

L47   assign o_apb_m2s.pwdata  = apb_m2s_q.pwdata ;

L48   assign o_apb_m2s.pwrite  = apb_m2s_q.pwrite ;

L50   assign o_apb_s2m.pready = !i_apb_m2s.penable ? 0 : apb_s2m_q.pready; // Delay on assert

L51   assign o_apb_s2m.pserr  = apb_s2m_q.pserr;

L52   assign o_apb_s2m.prdata = apb_s2m_q.prdata;
```

行號連結：[L32](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv#L32-L41)、[L44](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv#L44-L44)、[L45](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv#L45-L45)、[L46](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv#L46-L46)、[L47](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv#L47-L47)、[L48](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv#L48-L48)、[L50](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv#L50-L50)、[L51](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv#L51-L51)、[L52](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_ff.sv#L52-L52)

</details>
